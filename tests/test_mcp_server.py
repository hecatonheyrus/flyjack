"""MCP server over real stdio with the mock brain. Software checks only."""
import asyncio
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / '.mcp-deps'))
mcp = pytest.importorskip('mcp')
from mcp import ClientSession, StdioServerParameters  # noqa: E402
from mcp.client.stdio import stdio_client  # noqa: E402


def run(script):
    async def main():
        p = StdioServerParameters(command=sys.executable, args=['-m', 'flyjack.mcp_server'], cwd=str(ROOT))
        async with stdio_client(p) as (r, w):
            async with ClientSession(r, w) as s:
                await s.initialize()
                return await script(s)
    return asyncio.run(main())


async def call(s, name, **args):
    res = await s.call_tool(name, args)
    text = res.content[0].text if res.content else ''
    return res.isError, (json.loads(text) if not res.isError else text)


def test_no_tool_lets_the_client_choose_an_action():
    async def script(s):
        return (await s.list_tools()).tools
    for tool in run(script):
        props = tool.inputSchema.get('properties', {})
        assert 'action' not in props, tool.name
        assert not any('HIT' in json.dumps(v) and 'enum' in v for v in props.values()), tool.name


def test_mock_session_plays_with_fixed_decoder():
    async def script(s):
        err, _ = await call(s, 'play_hand', seed=1)
        assert err
        err, d = await call(s, 'load_brain', kind='mock', hit_body_ids=[1], stand_body_ids=[2])
        assert not err and d['diagnostic']
        err, msg = await call(s, 'play_hand', seed=1, punish_losses=True)
        assert err and 'learning' in msg
        err, h = await call(s, 'play_hand', seed=1, hands=3)
        assert not err and len(h['hands']) == 3 and h['diagnostic']
        for row in h['hands']:
            for dcs in row['decisions']:
                assert dcs['action'] == ('HIT' if dcs['hit_spikes'] > dcs['stand_spikes'] else 'STAND')
        err, _ = await call(s, 'read_output', path='/etc/passwd')
        assert err
        _, u = await call(s, 'unload_brain')
        return u['session_dir']
    session = ROOT / run(script)
    manifest = json.loads((session / 'manifest.json').read_text())
    assert manifest['interpretable_as_learning'] is False
    import shutil
    shutil.rmtree(session)
