"""Dựng lại app từ mã nguồn.
Chạy:  cd src && npm i html-minifier-terser@7.2.0 && python3 build.py
Kết quả ghi đè: ../index.html, ../404.html, ../quan-tri/index.html, ../apps-script/Kho.gs
"""
import json, os, subprocess
D = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.dirname(D.rstrip('/')) + '/'
js = lambda t: json.dumps(t, ensure_ascii=False).replace('</', '<\\/')
# 1. ghép mã kho chi nhánh: phần đầu + phần sao lưu 23h + lõi Sheet
b = open(D+'apps-script/Backup_goc.gs').read().split('\n')
start = [i for i, l in enumerate(b) if l.startswith('/* ---------- thư mục & tệp')][0]
tail = '\n'.join(b[start:]).replace("const tok=token_(), D=collect_(tok),", "const D=collect_(),").replace("reportStatus_(tok,nBm);", "reportStatus_(nBm);")
kho = open(D+'apps-script/Kho_dau.gs').read() + '\n' + tail + '\n\n' + open(D+'apps-script/core.gs').read()
open(D+'apps-script/Kho_full.gs', 'w').write(kho)
# 2. app chi nhánh: vá app gốc v48 (bỏ Firebase, thêm lớp kho, các thay đổi v2/v2.1)
subprocess.run(['python3', D+'p2.py', D+'app_goc_v48.html', D+'_app.html'], check=True)
subprocess.run(['python3', D+'p3.py', D+'_app.html'], check=True)   # v2.2: giao diện dễ dùng
subprocess.run(['python3', D+'p49.py', D+'_app.html', D+'_app.html'], check=True)   # v49: xuất file/hình, xếp ca 1–13 (dùng chung với app cũ)
subprocess.run(['python3', D+'p50.py', D+'_app.html', D+'_app.html'], check=True)   # v50: Báo cáo có tình trạng sức khoẻ, chat bớt giật, bấm @tên mở hồ sơ
subprocess.run(['python3', D+'p51.py', D+'_app.html', D+'_app.html'], check=True)   # v51: báo lỗi khi lưu thất bại, chat hết giật
subprocess.run(['python3', D+'p52.py', D+'_app.html', D+'_app.html'], check=True)   # v52: bớt tác vụ nền gây đơ
subprocess.run(['python3', D+'p53.py', D+'_app.html', D+'_app.html'], check=True)   # v53: khung ảnh ba mẹ ổn định trên iPhone
subprocess.run(['python3', D+'p54.py', D+'_app.html', D+'_app.html'], check=True)   # v54: Sổ ghi chú nhanh (điện thoại & iPad)
subprocess.run(['python3', D+'p57.py', D+'_app.html', D+'_app.html'], check=True)   # v57: chuông báo khi có thay đổi
subprocess.run(['python3', D+'p58.py', D+'_app.html', D+'_app.html'], check=True)   # v58: thu hồi báo cáo trong chat
subprocess.run(['python3', D+'p59.py', D+'_app.html', D+'_app.html'], check=True)   # v59: bỏ nút điểm danh hàng loạt
subprocess.run(['python3', D+'p60.py', D+'_app.html', D+'_app.html'], check=True)   # v60: bỏ nút Zalo, Chụp hình ở đầu trang
# 3. app quản trị
open(D+'_admin.html', 'w').write(open(D+'admin.html').read().replace('KHO_GS=__KHO_GS__', 'KHO_GS='+js(kho)))
# 4. nén và chép ra trang
mini = 'const {minify}=require("html-minifier-terser");const fs=require("fs");(async()=>{const [i,o]=process.argv.slice(1);fs.writeFileSync(o,await minify(fs.readFileSync(i,"utf8"),{collapseWhitespace:true,removeComments:true,minifyCSS:true,minifyJS:{compress:{passes:2},mangle:true}}))})()'
subprocess.run(['node', '-e', mini, D+'_app.html', R+'index.html'], check=True, cwd=D)
subprocess.run(['cp', R+'index.html', R+'404.html'], check=True)
subprocess.run(['node', '-e', mini, D+'_admin.html', R+'quan-tri/index.html'], check=True, cwd=D)
subprocess.run(['cp', D+'apps-script/Kho_full.gs', R+'apps-script/Kho.gs'], check=True)
# 2b. app CŨ (Firebase) v49: p49 + Điểm danh sang tab Ca. Ghi ra NGOÀI kho công khai (thư mục app-cu-v49 cạnh repo)
OUT=os.path.dirname(R.rstrip('/'))+'/app-cu-v49/'; os.makedirs(OUT,exist_ok=True)
subprocess.run(['python3', D+'p49.py', D+'app_goc_v48.html', D+'_cu1.html'], check=True)
subprocess.run(['python3', D+'p50.py', D+'_cu1.html', D+'_cu1.html'], check=True)
subprocess.run(['python3', D+'p51.py', D+'_cu1.html', D+'_cu1.html'], check=True)
subprocess.run(['python3', D+'p52.py', D+'_cu1.html', D+'_cu1.html'], check=True)
subprocess.run(['python3', D+'p53.py', D+'_cu1.html', D+'_cu1.html'], check=True)
subprocess.run(['python3', D+'pcu.py', D+'_cu1.html', OUT+'index.html'], check=True)
subprocess.run(['python3', D+'p3.py', OUT+'index.html'], check=True)   # Hướng dẫn trong chữ chức vụ, giống app mới
subprocess.run(['python3', D+'p54.py', OUT+'index.html', OUT+'index.html'], check=True)   # v54: Sổ ghi chú nhanh
subprocess.run(['python3', D+'p57.py', OUT+'index.html', OUT+'index.html'], check=True)   # v57: chuông báo
subprocess.run(['python3', D+'p58.py', OUT+'index.html', OUT+'index.html'], check=True)   # v58: thu hồi báo cáo trong chat
subprocess.run(['python3', D+'p59.py', OUT+'index.html', OUT+'index.html'], check=True)   # v59: bỏ nút điểm danh hàng loạt
subprocess.run(['python3', D+'p60.py', OUT+'index.html', OUT+'index.html'], check=True)   # v60: bỏ nút Zalo, Chụp hình ở đầu trang
print('Xong: index.html, 404.html, quan-tri/index.html, apps-script/Kho.gs')
