#!/usr/bin/env python3
"""Execute the providers' actual standards-drift advisory steps against mocked API fixtures."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import textwrap

ROOT = Path(__file__).resolve().parents[1]
BASH = shutil.which('bash')
JQ = shutil.which('jq')
assert BASH and JQ, 'The contract requires Bash and jq.'


def extract_advisory_step(filename):
    source = (ROOT / '.github/workflows' / filename).read_text()
    pattern = (
        r'      - name: Advise on standards drift\n'
        r'((?:        [^\n]*\n)*?)'
        r'        run: \|\n'
        r'((?:          [^\n]*\n)+)'
    )
    matches = re.findall(pattern, source)
    assert len(matches) == 1, (filename, len(matches))
    header, body = matches[0]
    assert 'continue-on-error: true' in header, (filename, 'missing continue-on-error: true')
    assert 'if: ${{ !cancelled() }}' in header, (filename, 'missing !cancelled() guard')
    script = textwrap.dedent(body)
    assert '--max-time 10' in script and '--connect-timeout 5' in script, (filename, 'missing short curl timeout')
    return script


def run_advisory(script, *, composer_lock=None, quality_config_ver=None, curl_responses=None, curl_fail=False):
    with tempfile.TemporaryDirectory(prefix='ran-drift-advisory-') as temporary:
        root = Path(temporary)
        work, tools = root / 'work', root / 'tools'
        work.mkdir()
        tools.mkdir()
        if composer_lock is not None:
            (work / 'composer.lock').write_text(json.dumps(composer_lock))
        if quality_config_ver is not None:
            pkg_dir = work / 'node_modules/@rocketsarenostalgic/quality-config'
            pkg_dir.mkdir(parents=True)
            (pkg_dir / 'package.json').write_text(json.dumps({'name': '@rocketsarenostalgic/quality-config', 'version': quality_config_ver}))

        responses_path = root / 'responses.json'
        responses_path.write_text(json.dumps(curl_responses or {}))
        curl_shim = tools / 'curl'
        curl_shim.write_text(
            f'''#!/usr/bin/env python3
import json, sys
if {curl_fail!r}:
    sys.stderr.write("network timeout\\n")
    sys.exit(28)
url = sys.argv[-1]
data = json.loads(open({str(responses_path)!r}).read())
for key, payload in data.items():
    if key in url:
        print(payload if isinstance(payload, str) else json.dumps(payload))
        sys.exit(0)
sys.exit(22)
'''
        )
        curl_shim.chmod(0o755)
        env = dict(os.environ, PATH=str(tools) + os.pathsep + os.environ['PATH'], GH_TOKEN='test-token')
        return subprocess.run([BASH, '-c', script], cwd=work, env=env, text=True, capture_output=True)


CS_RELEASES = [
    {'tag_name': 'v2.1.0', 'draft': False, 'prerelease': False},
    {'tag_name': 'v2.0.0', 'draft': False, 'prerelease': False},
    {'tag_name': 'v1.2.0-beta.1', 'draft': False, 'prerelease': True},
    {'tag_name': 'v1.9.0', 'draft': True, 'prerelease': False},
    {'tag_name': 'v1.1.0', 'draft': False, 'prerelease': False},
    {'tag_name': 'v1.0.1', 'draft': False, 'prerelease': False},
]
QC_RELEASES = [
    {'tag_name': 'v0.2.0', 'draft': False, 'prerelease': False},
    {'tag_name': 'v0.1.0', 'draft': False, 'prerelease': False},
]

# 1. WordPress plugin workflow (checks coding-standards + quality-config)
wp_script = extract_advisory_step('quality-wordpress-plugin.yml')

# Drift on 1.x must warn against 1.1.0 (not 2.1.0, not draft 1.9.0, not prerelease 1.2.0-beta.1)
res = run_advisory(
    wp_script,
    composer_lock={'packages-dev': [{'name': 'ran/coding-standards', 'version': 'v1.0.1'}]},
    quality_config_ver='0.1.0',
    curl_responses={'ran-coding-standards': CS_RELEASES, 'ran-quality-config': QC_RELEASES},
)
assert res.returncode == 0, res.stderr
assert '::warning title=Standards drift advisory::ran/coding-standards is locked at 1.0.1; latest release is 1.1.0.' in res.stdout, res.stdout
assert '::warning title=Standards drift advisory::@rocketsarenostalgic/quality-config is locked at 0.1.0; latest release is 0.2.0.' in res.stdout, res.stdout

# Aligned 1.1.0 + 0.2.0 -> zero warnings
res = run_advisory(
    wp_script,
    composer_lock={'packages-dev': [{'name': 'ran/coding-standards', 'version': 'v1.1.0'}]},
    quality_config_ver='0.2.0',
    curl_responses={'ran-coding-standards': CS_RELEASES, 'ran-quality-config': QC_RELEASES},
)
assert res.returncode == 0 and '::warning' not in res.stdout, (res.returncode, res.stdout, res.stderr)

# Numeric SemVer order check: 1.10.0 > 1.2.0 -> zero warnings
res = run_advisory(
    wp_script,
    composer_lock={'packages-dev': [{'name': 'ran/coding-standards', 'version': 'v1.10.0'}]},
    curl_responses={'ran-coding-standards': [{'tag_name': 'v1.2.0', 'draft': False, 'prerelease': False}]},
)
assert res.returncode == 0 and '::warning' not in res.stdout, (res.returncode, res.stdout)

# Missing standards package in composer.lock -> clean exit 0, zero warnings
res = run_advisory(
    wp_script,
    composer_lock={'packages-dev': [{'name': 'phpunit/phpunit', 'version': '11.0.0'}]},
    curl_fail=True,
)
assert res.returncode == 0 and '::warning' not in res.stdout, (res.returncode, res.stdout, res.stderr)

# API timeout / invalid JSON -> fail-open exit 0, zero warnings
for kwargs in (
    {'curl_fail': True},
    {'curl_responses': {'ran-coding-standards': 'not-json', 'ran-quality-config': 'not-json'}},
):
    res = run_advisory(
        wp_script,
        composer_lock={'packages-dev': [{'name': 'ran/coding-standards', 'version': 'v1.0.1'}]},
        quality_config_ver='0.1.0',
        **kwargs,
    )
    assert res.returncode == 0 and '::warning' not in res.stdout, (kwargs, res.returncode, res.stdout, res.stderr)

print('PASS quality-wordpress-plugin.yml standards drift advisory')

# 2. PHP library v2 workflow (2.x track)
lib_script = extract_advisory_step('quality-php-library-v2.yml')
res = run_advisory(
    lib_script,
    composer_lock={'packages-dev': [{'name': 'rocketsarenostalgic/coding-standards', 'version': 'v2.0.0'}]},
    curl_responses={'ran-coding-standards': CS_RELEASES},
)
assert res.returncode == 0, res.stderr
assert '::warning title=Standards drift advisory::rocketsarenostalgic/coding-standards is locked at 2.0.0; latest release is 2.1.0.' in res.stdout, res.stdout

res = run_advisory(
    lib_script,
    composer_lock={'packages-dev': [{'name': 'rocketsarenostalgic/coding-standards', 'version': 'v2.1.0'}]},
    curl_responses={'ran-coding-standards': CS_RELEASES},
)
assert res.returncode == 0 and '::warning' not in res.stdout, (res.returncode, res.stdout)
res = run_advisory(
    lib_script,
    composer_lock={'packages-dev': [{'name': 'phpunit/phpunit', 'version': '11.0.0'}]},
    curl_fail=True,
)
assert res.returncode == 0 and '::warning' not in res.stdout, (res.returncode, res.stdout, res.stderr)
print('PASS quality-php-library-v2.yml standards drift advisory')

# 3. Node quality workflow (quality-config only; skips cleanly if absent)
node_script = extract_advisory_step('quality-node.yml')
res = run_advisory(
    node_script,
    quality_config_ver='0.1.0',
    curl_responses={'ran-quality-config': QC_RELEASES},
)
assert res.returncode == 0, res.stderr
assert '::warning title=Standards drift advisory::@rocketsarenostalgic/quality-config is locked at 0.1.0; latest release is 0.2.0.' in res.stdout, res.stdout

res = run_advisory(node_script, curl_fail=True)
assert res.returncode == 0 and '::warning' not in res.stdout, (res.returncode, res.stdout)
print('PASS quality-node.yml standards drift advisory')
