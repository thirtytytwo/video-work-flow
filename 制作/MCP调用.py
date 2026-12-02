import asyncio,json,os,sys
from pathlib import Path
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
base=Path(__file__).resolve().parent
project=base.parent
bridge=project/'.lab/jianying-mcp'
async def run():
    action=sys.argv[1]
    executable=sys.executable
    env=dict(os.environ,PYTHONIOENCODING='utf-8')
    if action=='review':
        entry=base/'审片服务.py'
        args=dict(label=sys.argv[2],seconds=float(sys.argv[3]),recognize=len(sys.argv)<5 or sys.argv[4]!='noasr')
        tool='review_playback'
    else:
        entry=bridge/'run_mcp.py'; executable=str(bridge/'.venv/Scripts/python.exe')
        env.update(JIANYING_DRAFT_ROOT=str(Path.home()/'AppData/Local/JianyingPro/User Data/Projects/com.lveditor.draft'),JIANYING_INSTALL_DIR=str(Path.home()/'AppData/Local/JianyingPro/Apps/5.9.0.11632'))
        tool='inspect_jianying_draft'; args=dict(name=sys.argv[2],include_segments=True,limit=100)
    async with stdio_client(StdioServerParameters(command=executable,args=[str(entry)],env=env)) as (r,w):
        async with ClientSession(r,w) as session:
            await session.initialize()
            res=await session.call_tool(tool,args)
            print((res.content[0].text if res.content else str(res))[:1800],flush=True)
            if res.isError: raise RuntimeError('MCP call failed')
            if action!='review':
                (base/'证据'/(sys.argv[2]+'-mcp.json')).write_text(res.content[0].text,'utf8')
if __name__=='__main__': asyncio.run(run())
