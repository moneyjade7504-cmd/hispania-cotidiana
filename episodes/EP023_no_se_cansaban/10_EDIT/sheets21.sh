# bash sheets21.sh LETTERS PREFIX : contact sheets of every shot whose name starts with one of LETTERS, all parts at the same time
PY=/d/claude/unfolded-history-studio-v2/.venv/Scripts/python.exe; N=($($PY -c "from ep21 import SC; print(' '.join(s['name'] for s in SC if s['name'][0] in '$1'))" | tail -1 | tr -d '\r')); i=0; k=1
while [ $i -lt ${#N[@]} ]; do QC_NAMES=$(echo "${N[@]:$i:24}" | tr ' ' ,) QC_OUT=$2$k $PY qc_21.py | grep ERR -A6 & i=$((i+24)); k=$((k+1)); done; wait; ls qc/$2?_00.jpg
