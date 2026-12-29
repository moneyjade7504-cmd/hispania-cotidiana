# names of the shots in a file, comma separated
grep -o 'name="[a-z]*_[a-z_0-9]*"' $1 | cut -d'"' -f2 | sort -u | tr '\n' ',' | sed 's/,$//'
