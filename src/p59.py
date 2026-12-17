"""p59: bỏ hai nút điểm danh hàng loạt: "✓ Cả ca" (tab Ca tập) và "Đánh dấu N ba mẹ còn lại là có mặt" (Điểm danh).
Điểm danh từng ba mẹ như cũ. Dùng chung app cũ và mới.  python3 p59.py vào ra"""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src).read()
i = s.index('</head>'); s = s[:i] + '<style>/* v59 */#attAll,#caAll{display:none!important}</style>\n' + s[i:]
open(dst, 'w').write(s); print('p59 ok')
