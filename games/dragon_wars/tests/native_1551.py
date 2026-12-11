"""Unmodified VICE with the real 1551 ROM, drive CPU and disk controller."""
import json
import os
from pathlib import Path
import socket
import subprocess
import time

from vice_session import Session


class Native1551Session(Session):
    def __init__(self,exe,card,work):
        self.work=Path(work)
        self.next_debug=time.monotonic()+5
        self.transcript=[]
        self.log=(self.work/'vice.log').open('w')
        with socket.socket() as available:
            available.bind(('127.0.0.1',0))
            port=available.getsockname()[1]
        data=Path('/usr/local/share/vice')
        options=subprocess.run([exe,'-help'],capture_output=True,text=True,check=True).stdout
        traps='+trapdevice8' if '+trapdevice8' in options else '+virtualdev8'
        command=[exe,'-default','-nativemonitor','-directory',data,'-console',
                 '+sound','-warp',traps,'-drive8type','1551',
                 '-drive8truedrive','-drive8idle','0',
                 '-dos1551',data/'DRIVES/dos1551-318008-01.bin',
                 '-8',card/'DISK1.D64','-remotemonitor',
                 '-remotemonitoraddress',f'ip4://127.0.0.1:{port}']
        command=list(map(str,command))
        (self.work/'emulator.json').write_text(json.dumps(command,indent=2)+'\n')
        self.process=subprocess.Popen(command,env=os.environ.copy(),stdout=self.log,stderr=subprocess.STDOUT)
        deadline=time.monotonic()+30
        while True:
            try:
                self.sock=socket.create_connection(('127.0.0.1',port),timeout=.5)
                break
            except OSError:
                if self.process.poll() is not None or time.monotonic()>deadline:
                    raise RuntimeError('Native 1551 VICE did not start')
                time.sleep(.1)
        self.sock.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1)

    def command(self,cmd):
        result=super().command(cmd)
        if cmd=='r' and time.monotonic()>=self.next_debug:
            self.next_debug=time.monotonic()+10
            super().command('device 8:')
            drive=super().command('registers')
            super().command('device c:')
            ram=super().command('m 8:0500 8:050f')
            with (self.work/'drive-debug.txt').open('a') as log:
                log.write(result+drive+ram+'\n')
        return result
