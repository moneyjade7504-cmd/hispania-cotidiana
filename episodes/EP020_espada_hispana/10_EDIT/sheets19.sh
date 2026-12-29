# bash sheets19.sh SRC PREFIX : contact sheets of every shot of a source file, 4 runs at a time
PY=/d/claude/unfolded-history-studio-v2/.venv/Scripts/python.exe; N=($(grep -o 'name="[a-z_0-9]*"' $1 | cut -d'"' -f2)); i=0; k=1
while [ $i -lt ${#N[@]} ]; do QC_NAMES=$(echo "${N[@]:$i:24}" | tr ' ' ,) QC_OUT=$2$k $PY qc_19.py | grep ERR -A6 & i=$((i+24)); k=$((k+1)); done; wait; ls qc/$2?_00.jpg
