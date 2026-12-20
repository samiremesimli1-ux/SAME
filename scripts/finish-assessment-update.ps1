$ErrorActionPreference='Stop'
$server=Get-Process -Id 33704
if($server.ProcessName -ne 'python'){exit}
while(!$server.HasExited){
 $busy=& .\.venv\Scripts\python.exe -c "import sqlite3; c=sqlite3.connect('file:data/sunbul.db?mode=ro',uri=True);print(c.execute('select count(*) from lectures where progress < 100 and status not in (?,?)',('ready','failed')).fetchone()[0])"
 if($LASTEXITCODE -ne 0){exit}
 if($busy -eq '0'){
   if($server.HasExited){exit}
   Stop-Process -InputObject $server
   $server.WaitForExit()
   Start-Process -WindowStyle Hidden -FilePath .\.venv\Scripts\python.exe -ArgumentList '-X utf8 -m backend.launch' -RedirectStandardError same-assessment-server.log -RedirectStandardOutput same-assessment-out.log
   exit
 }
 Start-Sleep 20
}
