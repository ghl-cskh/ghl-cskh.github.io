"""p60: bỏ nút Zalo và nút Chụp hình ở đầu trang. Dùng chung app cũ và mới.  python3 p60.py vào ra"""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src).read()
assert 'id="zaloGrp"' in s and 'id="camApp"' in s
i = s.index('</head>'); s = s[:i] + '<style>/* v60 */#zaloGrp,#camApp{display:none!important}</style>\n' + s[i:]
open(dst, 'w').write(s); print('p60 ok')
