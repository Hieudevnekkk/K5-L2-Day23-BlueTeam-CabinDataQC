"""thu_ear.py — thử quy tắc EAR (TODO-4) trên 5 ca SAI cố ý và 5 ca ĐÚNG. Chạy: python src/thu_ear.py
Dữ liệu tổng hợp: mắt mở = chiều cao 4, khép = 0.5 (đơn vị điểm ảnh), khoé mắt cách nhau 20."""
import sys, os
from collections import defaultdict
sys.path.insert(0, os.path.dirname(__file__))
import kiem_cabin as q

def mat(h):
    d = {}
    for x0, (a, b, c1, c2, c3, c4) in ((100, (14, 18, 15, 21, 17, 19)), (200, (22, 26, 23, 29, 25, 27))):
        d[a] = (x0, 50); d[b] = (x0 + 20, 50)
        d[c1] = (x0 + 7, 50 - h); d[c2] = (x0 + 7, 50 + h); d[c3] = (x0 + 13, 50 - h); d[c4] = (x0 + 13, 50 + h)
    return d

def chay(khung):                       # khung: list (nhãn eye, chiều cao mắt) theo frame
    L = {"frames": defaultdict(list), "diem": defaultdict(list)}
    for f, (eye, h) in enumerate(khung):
        L["frames"]["c"].append({"frame": str(f), "eye": eye})
        for pid, (x, y) in mat(h).items():
            L["diem"][("c", f)].append(dict(clip="c", frame=str(f), group="F1", point_id=str(pid),
                                            x=str(x), y=str(y), occluded="0", outside="0"))
    q.FLAGS.clear(); q.todo4_dms_ear(L); return len(q.FLAGS)

def khep(n, tong=40, nhan="open"):     # n frame đầu mắt khép, còn lại mở
    return [(nhan, 0.5 if i < n else 4) for i in range(tong)]

SAI = {"SAI1 open nhưng mắt khép 5 frame": khep(5), "SAI2 6 frame": khep(6), "SAI3 10 frame": khep(10),
       "SAI4 15 frame": khep(15), "SAI5 20 frame (một nửa clip)": khep(20)}
DUNG = {"DUNG1 mọi thứ mở": [("open", 4)] * 30,
        "DUNG2 mắt khép thật, nhãn closed": [("closed", 0.5)] * 10 + [("open", 4)] * 20,
        "DUNG3 chỉ 4 frame khép (<5)": khep(4, 30),
        "DUNG4 kính: EAR thấp nhưng đều cả clip": [("open", 2.4)] * 30,
        "DUNG5 nhãn half khi khép một phần": [("half", 2)] * 8 + [("open", 4)] * 22}
if __name__ == "__main__":
    s = {k: chay(v) for k, v in SAI.items()}; d = {k: chay(v) for k, v in DUNG.items()}
    for k, v in {**s, **d}.items(): print(f"{v}  {k}")
    print("GIỚI HẠN 29/40 frame khép:", chay(khep(29)), "cờ")
    print(f"Sai có cờ: {sum(v == 1 for v in s.values())}/5 | Đúng bị cờ nhầm: {sum(v > 0 for v in d.values())}/5")
