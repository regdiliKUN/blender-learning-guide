# Blender 3.6 validation result

Status: official portable ZIP verified; runtime test blocked by extraction AccessDenied. No source or tests edited. No system security settings or permissions changed.

## Artifact and verification
- Official version: Blender 3.6.23 Windows x64 portable ZIP.
- Download URL: https://download.blender.org/release/Blender3.6/blender-3.6.23-windows-x64.zip
- Official checksum URL: https://download.blender.org/release/Blender3.6/blender-3.6.23.sha256
- Verified SHA256: e3296eba7eab32c2e5182459ec7614af32224eee2bd32c9d0a08ffd751c54f3b
- ZIP: <local-runtime-tests>\blender36-validation\blender-3.6.23-windows-x64.zip
- Machine-readable verification: download-evidence.json, alongside official .sha256 file.

## Extraction / runtime evidence
1. PowerShell Expand-Archive failed at blender-3.6.23-windows-x64\3.6\python\bin\python.exe: Access to the path is denied.
2. Ordinary Python zipfile.extractall into a fresh runtime/ directory failed at the same python.exe with PermissionError [Errno 13].
3. A diagnostic extraction skipping python.exe immediately failed at python3.dll in the same directory. This attempt did not produce a usable Blender runtime and was stopped; no further alternate path/permission/security workaround was attempted.
4. Directory inspection showed normal Directory attributes and inherited Allow ACLs including owner FullControl, but the actual cause of denial is unconfirmed. Do not call this proof of antivirus involvement.

No usable blender.exe exists. The attempted test command could not start; test-blender36.log contains that command-not-found error, not a passing test. Its EXIT_CODE= line must not be interpreted as runtime success.

## Remaining work
Complete real RNA/UI/install validation only after a normal official runtime can be extracted and launched. Existing source test is:
<local-addon-source>\tests\test_blender.py

Invocation after runtime is available:
blender.exe --background --factory-startup --python-exit-code 1 --python <test_blender.py>

Partial extraction directories are retained as evidence; they are not valid installations. Work is complete for this subtask with blocker accurately recorded.
