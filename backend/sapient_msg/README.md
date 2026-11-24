# SAPIENT v2.0 generated Python classes

These files were generated from Dstl's `SAPIENT-Proto-Files` tag
`BSI_Flex_335_v2.0_SAPIENT`, commit
`244a741c13bcee628f84944aef91e4a66854bd7d`. The upstream `.proto`
sources and their Apache 2.0 licence notice are under `backend/proto/`.
Generated Python code is not hand edited.

From `backend/`, regenerate with `grpcio-tools==1.84.0`:

```powershell
uv run --frozen --with grpcio-tools==1.84.0 python -c "import glob, grpc_tools, pathlib; from grpc_tools import protoc; base='proto'; files=sorted(glob.glob(base+'/sapient_msg/**/*.proto', recursive=True)); raise SystemExit(protoc.main(['protoc', '-I'+base, '-I'+str(pathlib.Path(grpc_tools.__file__).parent/'_proto'), '--python_out=.', *files]))"
```

This only changes generated protocol classes. Review changes to the upstream
standard and update the pinned commit deliberately before regenerating from a
different source revision.
