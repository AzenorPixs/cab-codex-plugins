"""Relais stdio stable : remplacement du moteur sans rejeu d'appel métier."""
import ast
import asyncio
import copy
import json
import os
from pathlib import Path
import re
import secrets
import sys
import time
from . import __version__
from .connector_process import identity
from .client import Client,ClientError

MAX_LINE=8*1024*1024
READ_TIMEOUT = 45
READ_TOOLS = frozenset({"session_delivery_status", "run_status", "run_stage_status", "finalization_status"})
MAX_EXPIRED_READS = 256

def installed_version():
    tree=ast.parse(Path(__file__).with_name('__init__.py').read_text())
    for node in tree.body:
        if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='__version__' for t in node.targets):
            value=ast.literal_eval(node.value)
            if isinstance(value,str):return value
    raise ValueError('connector-installed-version-invalid')

def key(value):return json.dumps(value,sort_keys=True,separators=(',',':'))

class Bridge:
    def __init__(self,agent):
        self.agent=agent;self.connector_id=secrets.token_hex(16);self.child=None;self.reader_task=None
        self.read_deadlines = {}
        self.expired_reads = set()
        self.pending={};self.server_pending=set();self.control={};self.initial=None;self.initialized=False
        self.version='';self.catalog='';self.state='STARTING';self.error='';self.serial=0
        self.lock=asyncio.Lock();self.output_lock=asyncio.Lock();self.bootstrap=None;self.stopped=False
        self.client_factory=Client;self.client=self.client_factory()
        self.uncertain=False;self.client_closed=False;self.worker_identity=None;self.stop_reports=[];self.write_uncertain=set()
        self.startup_nonce=None
        self.catalog_seen=False

    async def output(self,message):
        if self.client_closed:return
        raw=(json.dumps(message,separators=(',',':'),ensure_ascii=False)+'\n').encode()
        async with self.output_lock:
            sys.stdout.buffer.write(raw);sys.stdout.buffer.flush()

    async def send(self,message):
        if self.child is None or self.child.returncode is not None:raise ConnectionError('mcp-worker-unavailable')
        try:
            self.child.stdin.write((json.dumps(message,separators=(',',':'))+'\n').encode());await self.child.stdin.drain()
        except (OSError,RuntimeError) as error:
            if 'id' in message:self.write_uncertain.add(key(message['id']))
            self.state='FAILED'
            raise ConnectionError('mcp-worker-write-outcome-unconfirmed') from error

    async def spawn(self):
        self.startup_nonce=secrets.token_hex(16)
        self.catalog_seen=False
        self.version=''
        self.child=await asyncio.create_subprocess_exec('/usr/bin/cab','mcp-worker','--agent',self.agent,
            env={**os.environ,'CAB_MCP_WORKER_STARTUP':self.startup_nonce},
            stdin=asyncio.subprocess.PIPE,stdout=asyncio.subprocess.PIPE,stderr=None,limit=MAX_LINE+1)
        self.worker_identity=identity(self.child.pid)
        self.reader_task=asyncio.create_task(self.read_worker(self.child))

    def observe_worker_startup(self,message):
        if 'cab_worker_startup' not in message:
            return False
        version=message.get('version')
        if (not self.startup_nonce or message['cab_worker_startup']!=self.startup_nonce
                or not isinstance(version,str) or not re.fullmatch(r'(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){0,6}',version)):
            raise ValueError('mcp-worker-startup-invalid')
        self.startup_nonce=None
        self.version=version
        if self.catalog_seen:
            self.catalog=version
        return True

    def acknowledge_client(self,message):
        if message.get('method')=='notifications/initialized':self.initialized=True
        elif self.initial is not None and self.version and 'id' in message and message.get('method') in ('tools/list','tools/call'):
            self.initialized=True

    def record_read(self, marker, message):
        method = message.get('method')
        params = message.get('params') or {}
        name = params.get('name') if isinstance(params, dict) else None
        if method == 'tools/list' or method == 'tools/call' and isinstance(name, str) and name in READ_TOOLS:
            self.read_deadlines[marker] = (time.monotonic() + READ_TIMEOUT, name or method)

    async def expire_reads(self, now):
        for marker, (deadline, name) in list(self.read_deadlines.items()):
            if deadline > now or len(self.expired_reads) >= MAX_EXPIRED_READS:
                continue
            self.read_deadlines.pop(marker, None)
            original = self.pending.pop(marker, None)
            if original is None:
                continue
            self.expired_reads.add(marker)
            await self.output({'jsonrpc': '2.0', 'id': original['id'], 'error': {
                'code': -32002, 'message': 'cab-read-deadline-exceeded: ' + name}})

    def quiet(self):
        return not self.pending and not self.server_pending and not ((self.uncertain or self.write_uncertain) and self.child and self.child.returncode is None and identity(self.child.pid))

    async def stop_worker(self,process):
        import importlib
        from . import worker_stop
        importlib.reload(worker_stop)
        try:settings=(await asyncio.to_thread(self.client_factory().get,'connectors/policy'))['mcp_reload']
        except (ClientError,KeyError):settings={**worker_stop.DEFAULT,'allow_sigkill':False}
        async def boundary():
            if not self.quiet():return False
            try:allowed=(await asyncio.to_thread(self.client_factory().get,'connectors/policy')).get('stop_allowed') is True
            except ClientError:return False
            return allowed and self.quiet()
        report=await worker_stop.stop_child(process,self.agent,settings,boundary)
        if report['worker'] is None:report['worker']=self.worker_identity
        attempt=secrets.token_hex(16)
        sys.stderr.write(json.dumps({'component':'cab-mcp-stop','attempt_id':attempt,'state':report['state'],'stages':report['stages'],'reason':report['reason']})+'\n');sys.stderr.flush()
        self.stop_reports.append({'connector_id':self.connector_id,'attempt_id':attempt,'report':report})
        self.stop_reports=self.stop_reports[-128:]
        await self.flush_reports()
        return report

    async def flush_reports(self):
        for item in list(self.stop_reports):
            try:await asyncio.to_thread(self.client_factory().command,'connector.stop_report',item)
            except ClientError as error:
                if str(error) in ('not-found','connector-stop-worker-divergent'):self.stop_reports.remove(item)
                else:break
            else:self.stop_reports.remove(item)

    async def read_worker(self,process):
        try:
            while line:=await process.stdout.readline():
                if len(line)>MAX_LINE:raise ValueError('mcp-worker-frame-too-large')
                message=json.loads(line)
                if process is not self.child:return
                if self.observe_worker_startup(message):continue
                if self.bootstrap and message.get('id')==self.bootstrap[0]:
                    future=self.bootstrap[1];self.bootstrap=None
                    if not future.done():future.set_result(message)
                    continue
                if 'method' in message and 'id' in message:self.server_pending.add(key(message['id']))
                if 'id' in message and 'method' not in message:
                    marker = key(message['id'])
                    self.read_deadlines.pop(marker, None)
                    if marker in self.expired_reads:
                        self.expired_reads.discard(marker)
                        continue
                    if key(message['id']) in self.write_uncertain:
                        self.write_uncertain.discard(key(message['id']));continue
                    original=self.pending.pop(key(message['id']),None)
                    if original:
                        method=original.get('method')
                        if method=='initialize' and 'result' in message:
                            negotiated=message['result'].get('serverInfo',{}).get('version')
                            if negotiated and self.version and negotiated!=self.version:
                                raise ValueError('mcp-worker-version-divergent')
                            self.version=negotiated or self.version
                            if self.catalog_seen:self.catalog=self.version
                            message['result'].setdefault('capabilities',{}).setdefault('tools',{})['listChanged']=True
                        if method=='tools/list' and 'result' in message and isinstance(message['result'].get('tools'),list) and not message['result'].get('nextCursor'):
                            self.catalog_seen=True
                            self.catalog=self.version
                await self.output(message)
        except (OSError,ValueError,asyncio.LimitOverrunError) as error:
            self.error=type(error).__name__
        finally:
            if process is self.child:
                if self.pending or self.server_pending:self.uncertain=True
                self.state='FAILED'
                if self.bootstrap:
                    future=self.bootstrap[1];self.bootstrap=None
                    if not future.done():future.set_exception(ConnectionError('mcp-worker-stopped'))
                # Les appels indécis reçoivent une erreur, jamais un rejeu.
                for original in list(self.pending.values()):
                    await self.output({'jsonrpc':'2.0','id':original['id'],'error':{'code':-32001,'message':'mcp-worker-stopped-outcome-unconfirmed; read the durable CAB receipt; do not replay'}})
                self.pending.clear();self.server_pending.clear()
                self.read_deadlines.clear();self.expired_reads.clear()

    async def reload(self):
        async with self.lock:
            if not self.quiet() or not self.initialized:return
            self.state='RELOADING';old=self.child;task=self.reader_task
            if old and old.returncode is None:
                report=await self.stop_worker(old)
                if report['state']!='STOPPED':
                    self.state='FAILED';self.error=report['reason'];return
            if task:await task
            self.child=None;self.uncertain=False;self.write_uncertain.clear()
            self.catalog=''
            await self.spawn();self.serial+=1
            marker='cab-internal-'+self.connector_id+'-'+str(self.serial)
            future=asyncio.get_running_loop().create_future();self.bootstrap=(marker,future)
            await self.send({'jsonrpc':'2.0','id':marker,'method':'initialize','params':copy.deepcopy(self.initial)})
            reply=await asyncio.wait_for(future,20)
            if 'result' not in reply:raise ConnectionError('mcp-worker-handshake-failed')
            self.version=reply['result'].get('serverInfo',{}).get('version','')
            await self.send({'jsonrpc':'2.0','method':'notifications/initialized'})
            self.state='CATALOG_PENDING'
            await self.output({'jsonrpc':'2.0','method':'notifications/tools/list_changed'})

    async def heartbeat(self):
        if not self.child or not self.version or self.child.returncode is not None:return
        state='BUSY' if self.pending or self.server_pending else 'READY' if self.catalog==self.version else 'CATALOG_PENDING'
        if self.state=='FAILED':state='FAILED'
        body={'connector_id':self.connector_id,'worker_pid':self.child.pid,'loaded_version':self.version,'catalog_version':self.catalog,'relay_version':__version__,'pending':len(self.pending)+len(self.server_pending),'uncertain':bool(self.uncertain or self.write_uncertain),'state':state,'error':self.error}
        try:
            self.client=self.client_factory()
            await self.flush_reports()
            await asyncio.to_thread(self.client.command,'connector.heartbeat',body);self.error=''
        except ClientError as error:
            code=str(error)[:100]
            if self.error!=code:sys.stderr.write(json.dumps({'component':'cab-mcp-bridge','code':code})+'\n');sys.stderr.flush()
            self.error=code

    async def watch(self):
        next_recovery=0
        while not self.stopped:
            try:
                await self.expire_reads(time.monotonic())
                target=await asyncio.to_thread(installed_version)
                if self.initialized and self.quiet() and time.monotonic()>=next_recovery:
                    next_recovery=time.monotonic()+5
                    try:
                        reply=await asyncio.to_thread(self.client.command,'connector.recovery_claim',
                                                      {'connector_id':self.connector_id})
                    except ClientError:
                        reply={}
                    if reply.get('reload') is True:
                        await self.reload()
                        await self.heartbeat()
                        await asyncio.sleep(1)
                        continue
                if self.initialized and self.quiet() and (self.state=='FAILED' or self.child is None or self.child.returncode is not None or self.version!=target):
                    try:health=await asyncio.to_thread(self.client.get,'health')
                    except ClientError:health={}
                    if health.get('version')==target and health.get('state') in ('READY','UNINITIALIZED'):
                        try:
                            # Un fils dont l’arrêt est confirmé n'exige aucun arrêt ni API frontend.
                            if self.child is None or self.child.returncode is not None:
                                await self.reload()
                                await self.heartbeat()
                                await asyncio.sleep(1)
                                continue
                            policy=await asyncio.to_thread(self.client.get,'connectors/policy',connector_id=self.connector_id,version=target)
                            native=policy.get('native_control',{'mode':'fallback'})
                            if native['mode']=='request-native':
                                await asyncio.to_thread(self.client.command,'connector.native_reload',{'connector_id':self.connector_id,'version':target})
                            elif native['mode']=='fallback' and policy.get('stop_allowed',False):await self.reload()
                        except ClientError:self.error='native-control-waiting'
                await self.heartbeat()
            except (OSError,ValueError,ConnectionError,asyncio.TimeoutError):self.state='FAILED';self.error='connector-reload-failed'
            await asyncio.sleep(1)

    async def update(self,message):
        """Une admission puis lectures ; cette attente n'occupe pas le moteur."""
        params=message.get('params',{}).get('arguments',{});request_id=params.get('request_id');result=None
        try:
            self.client=self.client_factory()
            if set(params)-{'request_id','version','timeout_ms'} or not isinstance(request_id,str):raise ValueError('update-arguments-invalid')
            timeout=params.get('timeout_ms',1800000)
            if type(timeout) is not int or not 1000<=timeout<=1800000:raise ValueError('update-wait-invalid')
            try:result=await asyncio.to_thread(self.client.command,'system.update',{'request_id':request_id,'version':params.get('version','')})
            except ClientError as error:
                result={'request_id':request_id,'state':'ADMISSION_UNCONFIRMED','error':str(error),'retry_execution':False}
            deadline=time.monotonic()+timeout/1000
            while result['state'] not in ('OK','FAILED','UNKNOWN','RELOAD_REQUIRED','ADMISSION_UNCONFIRMED') and time.monotonic()<deadline:
                await asyncio.sleep(1)
                try:result=await asyncio.to_thread(self.client.command,'system.update.status',{'request_id':request_id})
                except ClientError as error:
                    if str(error)!='cab-unavailable':raise
            await self.output({'jsonrpc':'2.0','id':message['id'],'result':{'content':[{'type':'text','text':json.dumps(result)}],'structuredContent':result,'isError':False}})
        except (ValueError,ClientError) as error:
            await self.output({'jsonrpc':'2.0','id':message['id'],'result':{'content':[{'type':'text','text':str(error)}],'isError':True}})
        finally:self.control.pop(key(message['id']),None)

    async def serve(self):
        await self.spawn();watcher=asyncio.create_task(self.watch())
        reader=asyncio.StreamReader(limit=MAX_LINE+1);protocol=asyncio.StreamReaderProtocol(reader)
        await asyncio.get_running_loop().connect_read_pipe(lambda:protocol,sys.stdin.buffer)
        try:
            while line:=await reader.readline():
                if len(line)>MAX_LINE:raise ValueError('mcp-client-frame-too-large')
                message=json.loads(line)
                if not isinstance(message,dict):raise ValueError('mcp-client-frame-invalid')
                if message.get('method')=='initialize':self.initial=copy.deepcopy(message.get('params',{}))
                self.acknowledge_client(message)
                if message.get('method')=='notifications/cancelled':
                    task=self.control.get(key(message.get('params',{}).get('requestId')))
                    if task:task.cancel();continue
                if message.get('method')=='tools/call' and message.get('params',{}).get('name')=='cab_update' and 'id' in message:
                    marker=key(message['id'])
                    if marker in self.pending or marker in self.control:raise ValueError('mcp-request-id-in-use')
                    self.control[marker]=asyncio.create_task(self.update(message));continue
                async with self.lock:
                    marker=key(message.get('id'))
                    if 'id' in message and 'method' in message:
                        if marker in self.pending or marker in self.control:raise ValueError('mcp-request-id-in-use')
                        if marker in self.expired_reads:
                            await self.output({'jsonrpc': '2.0', 'id': message['id'], 'error': {
                                'code': -32002, 'message': 'cab-read-id-awaiting-discard'}})
                            continue
                        self.pending[marker]=message
                        self.record_read(marker, message)
                    elif 'id' in message:self.server_pending.discard(marker)
                    try:
                        if self.state=='FAILED':raise ConnectionError('mcp-worker-unavailable')
                        await self.send(message)
                    except ConnectionError:
                        if 'id' in message and 'method' in message:
                            self.pending.pop(marker,None)
                            self.read_deadlines.pop(marker, None)
                            await self.output({'jsonrpc':'2.0','id':message['id'],'error':{'code':-32001,'message':'mcp-worker-unavailable-no-replay'}})
        finally:
            self.stopped=True;self.client_closed=True;watcher.cancel()
            try:await asyncio.to_thread(self.client_factory().command,'connector.disconnected',{'connector_id':self.connector_id})
            except ClientError:pass
            await asyncio.gather(watcher,return_exceptions=True)
            for task in self.control.values():task.cancel()
            await asyncio.gather(*self.control.values(),return_exceptions=True)
            # Une disparition du client ne transforme pas une requête en autorisation de kill.
            while self.child and identity(self.child.pid) and not self.quiet():await asyncio.sleep(.2)
            if self.child:
                report=await self.stop_worker(self.child)
                if report['state']!='STOPPED':await self.child.wait()
            if self.reader_task:await self.reader_task

def run(agent):asyncio.run(Bridge(agent).serve())
