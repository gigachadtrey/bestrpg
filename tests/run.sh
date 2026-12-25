r(){ t=$1; shift; (env "$@" timeout ${TL:-70} node lib.js ${SZ:-960 540} $t ./${JS:-st.js} > $t.log 2>&1 </dev/null); }
