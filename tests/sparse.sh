#!/usr/bin/env bash
# Run with bash tests/sparse.sh from the repository root (PyYAML and Git LFS).
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp -r checkout-lfs "$tmp/action"
cd "$tmp"
set -eu
export GITHUB_ACTION_PATH=$PWD/action RUNNER_TEMP=$PWD GH_TOKEN=fake GITHUB_SERVER_URL=file://$PWD GITHUB_REPOSITORY=local GITHUB_OUTPUT=$PWD/out INCLUDE='Assets/**,Packages/**'
python3 - <<'PY'
import yaml
s=yaml.safe_load(open('action/action.yml'))['runs']['steps']
for i in [0,2]:open('step'+str(i),'w').write(s[i]['run'])
PY
git init -q --bare local.git
git init -q src
cd src
git config user.name test
git config user.email test@example.org
git lfs install --local
git lfs track '*.bin'
mkdir Assets docs
echo data > 'Assets/test a.bin'
echo second > Assets/b.bin
echo skip > docs/skip.bin
git add .
git commit -qm fixture
git remote add origin ../local.git
git push -q origin HEAD
cd ..
git -C local.git config uploadpack.allowFilter true
GIT_LFS_SKIP_SMUDGE=1 git clone -q --filter=blob:none --sparse "file://$PWD/local.git" work
cd work
GIT_LFS_SKIP_SMUDGE=1 git sparse-checkout set Assets
git remote set-url origin file:///unavailable
bash ../step0
export MANIFEST=$(sed -n 's/path=//p' ../out)
cat "$MANIFEST"
sed -i 's|$GITHUB_SERVER_URL/$GITHUB_REPOSITORY.git/info/lfs|$GITHUB_SERVER_URL/$GITHUB_REPOSITORY.git|' ../step2
bash ../step2
grep -qx data 'Assets/test a.bin'
test ! -e docs/skip.bin
test "$(wc -l < "$MANIFEST")" = 2
mv ../local.git ../offline
bash ../step2
mv ../offline ../local.git
obj=$(find .git/lfs/objects -type f | head -1)
unlink "$obj"
echo bad > "$obj"
bash ../step2
INCLUDE='none/**' GITHUB_OUTPUT=../empty bash ../step0
test ! -s ../empty
