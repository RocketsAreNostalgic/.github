#!/usr/bin/env python3
"""Execute the shared Plugin Check workflow's own steps against good and bad input."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import textwrap
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT / '.github/workflows/plugin-check.yml').read_text()
CLEAN = 'Success: Checks complete. No errors found.\n'
SLUG = 'example-plugin'
passed = 0


def step(name):
    """Return the shipped shell and script of one named step."""
    found = re.findall(
        rf'      - name: {re.escape(name)}\n        shell: ([^\n]+)\n        run: \|\n((?:          [^\n]*\n|\n)+)',
        SOURCE,
    )
    assert len(found) == 1, (name, 'step extraction changed', len(found))
    return found[0][0], textwrap.dedent(found[0][1])


def check(name, expected, message='', prepare=None, case='', **env):
    """Run one step in an empty workspace and require its result and message."""
    global passed
    shell, script = step(name)
    with tempfile.TemporaryDirectory(prefix='ran-plugin-check-') as temporary:
        root = Path(temporary)
        work, runner_temp = root / 'work', root / 'temp'
        work.mkdir()
        runner_temp.mkdir()
        if prepare:
            prepare(work, runner_temp)
        path = root / 'step'
        path.write_text(script)
        command = ['bash', str(path)] if shell == 'bash' else [sys.executable, '-I', str(path)]
        assert shell in ('bash', 'python3 -I {0}'), shell
        result = subprocess.run(command, cwd=work, text=True, capture_output=True, env={
            'PATH': f'{root / "tools"}{os.pathsep}{os.environ["PATH"]}',
            'RUNNER_TEMP': str(runner_temp), 'RAN_SLUG': SLUG, 'RAN_LEVEL': 'directory', **env,
        })
    output = result.stdout + result.stderr
    assert (result.returncode == 0) == expected, (name, case, result.returncode, output)
    assert message in output, (name, case, output)
    assert not re.search(r'^::', output, re.M), (name, case, 'printed a workflow command')
    passed += 1


def finding(kind='ERROR', code='example_code', file='includes/Admin.php', message='Text'):
    """Build one Plugin Check finding."""
    return {'file': file, 'line': 3, 'column': 1, 'type': kind, 'code': code, 'message': message, 'docs': ''}


def exception(**changes):
    """Build one accepted exception, dropping any field set to None."""
    entry = {'code': 'example_code', 'file': 'includes/Admin.php', 'reason': 'Reviewed.', **changes}
    return {key: value for key, value in entry.items() if value is not None}


def evaluate(case, expected, report, exceptions=None, message='', level='directory'):
    """Run the evaluator on a raw report and optional exceptions file."""
    def prepare(work, runner_temp):
        text = report if isinstance(report, str) else json.dumps(report)
        (runner_temp / 'plugin-check.txt').write_text(text)
        if exceptions is not None:
            (work / '.github').mkdir()
            text = exceptions if isinstance(exceptions, str) else json.dumps(exceptions)
            (work / '.github/plugin-check-exceptions.json').write_text(text)
    check('Evaluate the findings against the caller\'s exceptions', expected, message, prepare, case, RAN_LEVEL=level)


for level in ('directory', 'distribution'):
    evaluate('clean', True, CLEAN, level=level)
    evaluate('clean with no exceptions', True, CLEAN, [], level=level)
    evaluate('error', False, [finding()], message='1 not accepted', level=level)
    evaluate('accepted error', True, [finding()], [exception()], message='accepted', level=level)
    evaluate('stale exception', False, CLEAN, [exception()], message='exception mismatch', level=level)
    # Empty or broken output means the check didn't finish, whatever the level.
    evaluate('empty output', False, '', message='not a result', level=level)
    evaluate('truncated output', False, '[{"file": "a.php"', message='not a result', level=level)
    evaluate('notice before output', False, 'Notice: x\n' + json.dumps([finding('WARNING')]), message='not a result', level=level)
    evaluate('clean message with extra output', False, CLEAN + '::error::x', message='not a result', level=level)
    for malformed in ([], {}, None, ['x'], [finding('NOTICE')], [finding(code='')], [finding(file=None)]):
        evaluate(f'malformed {malformed}', False, malformed or json.dumps(malformed), message='not a list of findings', level=level)
evaluate('warning at directory', False, [finding('WARNING')], message='1 not accepted')
evaluate('warning at distribution', True, [finding('WARNING')], message='reported', level='distribution')
evaluate('accepted warning', True, [finding('WARNING')], [exception()])
evaluate('other code', False, [finding(code='other')], [exception()], message='1 not accepted, 1 exception')
evaluate('other file', False, [finding(file='includes/admin.php')], [exception()], message='1 not accepted, 1 exception')
evaluate('second finding', False, [finding(), finding()], [exception()], message='"found": 2')
evaluate('counted findings', True, [finding(), finding()], [exception(count=2)])
evaluate('fixed one of two', False, [finding()], [exception(count=2)], message='"found": 1')
evaluate('one unaccepted finding remains', False, [finding(), finding(code='other')], [exception()], message='1 not accepted')
evaluate('plugin text cannot start a command', False, [finding(message='x\n::error::y')])
for broken in (
    exception(reason=None), exception(reason=' '), exception(code=None), exception(file=''), exception(file=1),
    exception(extra='x'), exception(count=0), exception(count=True), exception(count='1'), 'text',
):
    evaluate(f'broken exception {broken}', False, [finding()], [broken], message='exception 1 needs')
evaluate('repeated exception', False, [finding()], [exception(), exception()], message='exception 2 repeats')
evaluate('exceptions are not JSON', False, CLEAN, '{', message='not valid JSON')
evaluate('exceptions are not a list', False, CLEAN, {'exceptions': []}, message='must hold a list')
evaluate('empty exceptions file', False, CLEAN, '', message='not valid JSON')
check('Evaluate the findings against the caller\'s exceptions', False, case='no report')

for level, expected in (('directory', True), ('distribution', True), ('', False), ('Directory', False), ('directory,general', False)):
    check('Require a supported level and slug', expected, case=level, RAN_LEVEL=level)
for slug in ('', '../other', 'Example', '--path=x', 'a b', 'a\nb'):
    check('Require a supported level and slug', False, 'plugin-slug', case=slug, RAN_SLUG=slug)


def archives(**contents):
    """Return a step preparation that writes ZIPs with the given entry names."""
    def prepare(_work, runner_temp):
        (runner_temp / 'release').mkdir()
        (runner_temp / 'release/example-plugin.zip.sha256').write_text('x')
        for name, entries in contents.items():
            with zipfile.ZipFile(runner_temp / f'release/{name}.zip', 'w') as archive:
                for entry in entries:
                    archive.writestr(entry, 'x')
    return prepare


good = [f'{SLUG}/{SLUG}.php', f'{SLUG}/includes/Admin.php']
for case, expected, contents in (
    ('one plugin', True, {'a': good}),
    ('no ZIP', False, {}),
    ('two ZIPs', False, {'a': good, 'b': good}),
    ('wrong folder', False, {'a': ['other/other.php']}),
    ('second folder', False, {'a': [*good, 'other/x.php']}),
    ('file at the root', False, {'a': [*good, 'x.php']}),
):
    check('Require one release ZIP for this plugin', expected, prepare=archives(**contents), case=case)
check('Require one release ZIP for this plugin', False, case='corrupt', prepare=lambda _work, temp: (
    (temp / 'release').mkdir(), (temp / 'release/a.zip').write_text('x')))

# A stand-in for WP-CLI. It rejects a call Plugin Check would not set up early.
WP = f'''#!{sys.executable}
import os, sys
arguments = sys.argv[1:]
if arguments[:2] == ['plugin', 'list-checks']:
    print('slug')
    print('static\\nruntime')
elif arguments[:3] == ['plugin', 'check', '{SLUG}'] and '--categories=' + os.environ['CATEGORIES'] in arguments:
    if 'RAN' in os.environ:
        open(os.environ['RAN_CHECKS_FILE'], 'w').write(os.environ['RAN'])
    print('partial')
    sys.exit(int(os.environ.get('STATUS', 0)))
else:
    sys.exit('unexpected call')
'''


def fake_wp(_work, runner_temp):
    """Put the WP-CLI stand-in first on PATH."""
    tools = runner_temp.parent / 'tools'
    tools.mkdir()
    (tools / 'wp').write_text(WP)
    (tools / 'wp').chmod(0o755)


BOTH = 'runtime\nstatic\n'
for case, expected, message, env in (
    ('directory runs every category', True, '', {'RAN': BOTH, 'CATEGORIES': ''}),
    ('distribution leaves out plugin_repo', True, '', {
        'RAN': BOTH, 'RAN_LEVEL': 'distribution', 'CATEGORIES': 'general,security,performance,accessibility'}),
    ('crash', False, 'exit status 255', {'RAN': BOTH, 'CATEGORIES': '', 'STATUS': '255'}),
    ('runtime checks skipped', False, 'did not run every check', {'RAN': 'static\n', 'CATEGORIES': ''}),
    ('no early runner', False, 'did not run every check', {'RAN': '\n', 'CATEGORIES': ''}),
    ('checks never recorded', False, 'did not run every check', {'CATEGORIES': ''}),
):
    check('Run Plugin Check', expected, message, fake_wp, case, **env)



def changelog(case, expected, message, readme, branch='release-please--branches--main', **env):
    """Run the changelog step for version 1.2.0 with the given readme."""
    def prepare(_work, runner_temp):
        tools = runner_temp.parent / 'tools'
        tools.mkdir()
        (tools / 'wp').write_text(f'#!/bin/sh\n[ "$1 $2 $3 $4" = "plugin get {SLUG} --field=version" ] && echo 1.2.0\n')
        (tools / 'wp').chmod(0o755)
        with zipfile.ZipFile(runner_temp / 'plugin.zip', 'w') as archive:
            archive.writestr(f'{SLUG}/readme.txt', readme)
    check('Require the release\'s own changelog entry', expected, message, prepare, case, **{
        'GITHUB_REF_NAME': branch, **env})


def readme(*entries, title='== Changelog =='):
    """Build a readme whose changelog comes after another section with the same kind of heading."""
    return '\n'.join(['=== Example ===', '== FAQ ==', '= 9.9.9 =', '', title, *entries, '== Upgrade Notice ==', '= 1.2.0 =', ''])


RIGHT, WRONG = readme('= 1.2.0 =', '* New.', '= 1.1.0 ='), readme('= 1.3.0 =', '* New.', '= 1.2.0 =')
changelog('right version', True, 'is 1.2.0', RIGHT)
for heading in ('=1.2.0=', '=  1.2.0  =', '=\t1.2.0 =\t', '= 1.2.0 - 2026-01-02 =', '= 1.2.0 =\r'):
    changelog(f'spacing {heading!r}', True, 'is 1.2.0', readme(heading, '* New.'))
changelog('section spacing', True, 'is 1.2.0', readme('= 1.2.0 =', title='==  changelog=='))
changelog('newer entry', False, 'This release is 1.2.0, but the newest changelog entry in readme.txt is 1.3.0.', WRONG)
changelog('older entry', False, 'correct readme.txt on main', readme('= 1.1.0 ='))
changelog('longer version', False, 'is 1.2.0.1.', readme('= 1.2.0.1 ='))
changelog('no entries', False, 'is missing', readme())
changelog('no changelog', False, 'is missing', readme('= 1.2.0 =', title='== Notes =='))
changelog('pull request from the release branch', False, 'is 1.3.0', WRONG, '7/merge', GITHUB_HEAD_REF='release-please--branches--main')
changelog('ordinary pull request', True, 'was not checked', WRONG, '7/merge', GITHUB_HEAD_REF='fix/release-please--example')
changelog('after the merge', True, 'was not checked', WRONG, 'main')
changelog('distribution', True, 'was not checked', WRONG, RAN_LEVEL='distribution')

print(f'PASS plugin-check.yml: {passed} cases run against its shipped steps')
