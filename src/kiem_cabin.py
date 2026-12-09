"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics
from collections import Counter, defaultdict

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2: check_danh_tinh.py. Chỉ bắt dạng Ho_Ten và chữ GPS."""
    bt = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+|GPS|gps")
    for r in L["manifest"]:
        if bt.search(r["file"] + " " + r["ghi_chu"]):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh", "cao", "Ô 2", "DANH TINH")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.
    """
    cac_muc = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
    for dong in L["manifest"]:
        if dong["source"] != "real":
            continue
        ma_phieu = dong["consent_id"].strip()
        phieu = L["phieu"].get(ma_phieu)
        if not ma_phieu:
            quy_tac, chi_tiet = "thieu_phieu", "Clip thật thiếu mã phiếu"
        elif phieu is None:
            quy_tac, chi_tiet = "phieu_khong_ton_tai", f"Không tìm thấy phiếu {ma_phieu}"
        elif phieu["person_id"] != dong["person_id"]:
            quy_tac = "phieu_sai_nguoi"
            chi_tiet = f"Phiếu {ma_phieu} của {phieu['person_id']}, clip của {dong['person_id']}"
        else:
            ly_do = [f"chưa tick {muc}" for muc in cac_muc if phieu[muc] != "1"]
            if phieu["nguoi_tick"] != "nguoi_tham_gia":
                ly_do.append("người tham gia không tự tick")
            if phieu["trang_thai"] == "da_rut":
                ly_do.append("đã rút đồng ý")
            if not ly_do:
                continue
            quy_tac, chi_tiet = "phieu_khong_hop_le", f"Phiếu {ma_phieu}: {', '.join(ly_do)}"
        flag("hoso", dong["file"], "consent_id", quy_tac, "cao", "Ô 2", chi_tiet)

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    tap_theo_nguoi = defaultdict(set)
    so_clip = Counter()
    for dong in L["manifest"]:
        ten_file = dong["file"]
        tap = L["chia_tap"].get(ten_file)
        ma_nguoi = dong["person_id"]
        if dong["source"] in {"synth", "synthetic"} and tap == "test":
            flag("hoso", ten_file, "split", "synth_trong_test", "cao", "Ô 3",
                 "Dữ liệu synthetic nằm trong tập test")
        if ma_nguoi and tap in {"train", "test"}:
            tap_theo_nguoi[ma_nguoi].add(tap)
        if dong["source"] == "real" and ma_nguoi in L["nguoi"]:
            phu_kien = L["nguoi"][ma_nguoi]["phu_kien"]
            so_clip[phu_kien, dong["light"]] += 1

    for ma_nguoi, cac_tap in tap_theo_nguoi.items():
        if cac_tap == {"train", "test"}:
            flag("hoso", ma_nguoi, "split", "ro_ri_nguoi", "cao", "Ô 3",
                 "Người tham gia có dữ liệu trong cả train và test")

    ma_tran = L["muc_tieu"]
    muc_tieu = ma_tran["muc_tieu_moi_o"]
    for phu_kien in ma_tran["hang"]:
        for anh_sang in ma_tran["cot"]:
            so_luong = so_clip[phu_kien, anh_sang]
            if so_luong < muc_tieu:
                flag("hoso", "ma_tran", f"{phu_kien}|{anh_sang}", "o_thieu", "tb", "Ô 1",
                     f"{so_luong} clip thật, mục tiêu {muc_tieu}")

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame:
    a) trong một sự kiện eyes_closed không được có frame eye=open; sự kiện yawn/phone phải có
       ít nhất một nửa số frame mouth=yawn / gaze=phone;
    b) đoạn eye=closed liên tục >= 16 frame, mouth=yawn >= 30, gaze=phone >= 30 mà không có
       sự kiện cùng loại phủ ít nhất một nửa -> thiếu sự kiện.
    Hàm runs() trong cabin_chuan trả về các đoạn liên tiếp.
    Sau giờ thực hành, bổ sung nhãn frame ngoài GIA_TRI và hai sự kiện cùng loại chồng nhau.
    Dùng các mã quy tắc trong bảng mã QC để report được chấm đúng loại lỗi.
    """
    # sự kiện -> (cột nhãn frame, giá trị tương ứng)
    NHAN = {"eyes_closed": ("eye", "closed"), "yawn": ("mouth", "yawn"), "phone": ("gaze", "phone")}

    for clip, frs in L["frames"].items():
        # --- nhãn frame ngoài tập giá trị (GIA_TRI) ---
        for cot, hop_le in GIA_TRI.items():
            sai = [int(r["frame"]) for r in frs if r[cot] not in hop_le]
            for a, b in gop_frame(sai):
                gt = sorted({r[cot] for r in frs if a <= int(r["frame"]) <= b})
                flag("dms", clip, f"{a}-{b}", "gia_tri_khong_hop_le", "cao", "DMS",
                     f"cột {cot} có giá trị ngoài tập {hop_le}: {gt}")

        # --- b) đoạn nhãn dài mà không có sự kiện cùng loại phủ >= 1/2 ---
        so_frame = [int(r["frame"]) for r in frs]
        for ev, (cot, gt) in NHAN.items():
            la = [r[cot] == gt for r in frs]
            for i, j in runs(la):
                a, b = so_frame[i], so_frame[j]
                n = b - a + 1
                if n < SO_FRAME_TOI_THIEU[ev]:
                    continue
                phu = 0
                for e in L["events"].get(clip, []):
                    if e["event"] != ev:
                        continue
                    s0, t0 = int(e["start"]), int(e["end"])
                    if t0 < s0:
                        s0, t0 = t0, s0        # đảo start/end: đã có cờ end_nho_hon_start, vẫn tính là phủ
                    phu = max(phu, max(0, min(b, t0) - max(a, s0) + 1))
                if phu * 2 < n:
                    flag("dms", clip, f"{a}-{b}", "frame_thieu_su_kien", "cao", "DMS",
                         f"{cot}={gt} liên tục {n} frame nhưng sự kiện {ev} chỉ phủ {phu}/{n} frame")

    # --- a) sự kiện lệch nhãn frame; d) hai sự kiện cùng loại chồng nhau ---
    for clip, evs in L["events"].items():
        mp = {int(r["frame"]): r for r in L["frames"].get(clip, [])}
        for e in evs:
            ev = e["event"]
            if ev not in NHAN:
                flag("dms", clip, "", "gia_tri_khong_hop_le", "cao", "DMS",
                     f"dòng {e['row']}: tên sự kiện '{ev}' ngoài {SU_KIEN}")
                continue
            s0, t0 = int(e["start"]), int(e["end"])
            if t0 < s0:
                continue                      # đã có end_nho_hon_start ở dms_bang_su_kien
            if t0 - s0 + 1 < SO_FRAME_TOI_THIEU[ev]:
                continue                      # quá ngắn: đã có su_kien_qua_ngan
            cot, gt = NHAN[ev]
            trong = [mp[f] for f in range(s0, t0 + 1) if f in mp]
            if not trong:
                flag("dms", clip, f"{s0}-{t0}", "su_kien_vs_frame", "cao", "DMS",
                     f"dòng {e['row']}: {ev} nằm ngoài các frame có nhãn")
                continue
            if ev == "eyes_closed":
                mo = [int(r["frame"]) for r in trong if r["eye"] == "open"]
                if mo:
                    flag("dms", clip, f"{s0}-{t0}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {e['row']}: eyes_closed nhưng {len(mo)}/{len(trong)} frame eye=open "
                         f"(vd frame {mo[0]})")
                continue
            khop = sum(1 for r in trong if r[cot] == gt)
            if khop * 2 < len(trong):
                flag("dms", clip, f"{s0}-{t0}", "su_kien_vs_frame", "cao", "DMS",
                     f"dòng {e['row']}: {ev} nhưng chỉ {khop}/{len(trong)} frame có {cot}={gt}")

        hop = [e for e in evs if e["event"] in NHAN and int(e["end"]) >= int(e["start"])]
        for i in range(len(hop)):
            for j in range(i + 1, len(hop)):
                x, y = hop[i], hop[j]
                if x["event"] != y["event"]:
                    continue
                a = max(int(x["start"]), int(y["start"])); b = min(int(x["end"]), int(y["end"]))
                if a <= b:
                    flag("dms", clip, f"{a}-{b}", "chong_lan", "cao", "DMS",
                         f"dòng {x['row']} và {y['row']}: hai sự kiện {x['event']} chồng nhau")

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    ear_dem = {}
    for clip, fr in L["frames"].items():
        ear = {}                                   # (frame, mat) -> EAR
        for r in fr:
            f = int(r["frame"]); d = diem_dung_duoc(L, clip, f)
            for mat in ("mattrai", "matphai"):
                v = ear_mat(d, mat)
                if v is not None: ear[(f, mat)] = v
        thap = set()
        for mat in ("mattrai", "matphai"):
            mo = [ear[(int(r["frame"]), mat)] for r in fr if r["eye"] == "open" and (int(r["frame"]), mat) in ear]
            if not mo: continue
            nguong = 0.45 * statistics.median(mo)  # mức mở riêng của clip này
            bat = [r["eye"] == "open" and ear.get((int(r["frame"]), mat), 9) < nguong for r in fr]
            for a, b in runs(bat):
                if b - a + 1 >= 5: thap.update(int(fr[i]["frame"]) for i in range(a, b + 1))
        for a, b in gop_frame(thap):
            flag("dms", clip, f"{a}-{b}", "ear_vs_nhan", "tb", "Bài 3 × DMS",
                 f"eye=open nhưng EAR < 45% mức mở của clip ({b - a + 1} frame): nhãn sai hay điểm mắt sai?")

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    bao = defaultdict(list)                        # (quy_tac, clip) -> list frame
    for (clip, f), rows in sorted(L["diem"].items()):
        g = Counter((r["group"], r["point_id"]) for r in rows)
        for (gr, pid), n in g.items():
            if n > 1: bao[("trung_point_id", clip)].append(f)
        co = {int(r["point_id"]) for r in rows}
        for sk, ids in SKELETON.items():
            if not co & set(ids): bao[("thieu_skeleton", clip)].append(f)
        if any(r["occluded"] == "1" and r["outside"] == "1" for r in rows):
            bao[("occ_va_out", clip)].append(f)
        d = diem_dung_duoc(L, clip, f)
        for trai, phai in (("mattrai", "matphai"), ("longmaytrai", "longmayphai")):
            xt = [d[i][0] for i in SKELETON[trai] if i in d]; xp = [d[i][0] for i in SKELETON[phai] if i in d]
            if xt and xp and statistics.mean(xt) >= statistics.mean(xp):
                bao[("dao_trai_phai", clip)].append(f); break
    muc = {"trung_point_id": "tb", "thieu_skeleton": "cao", "occ_va_out": "tb", "dao_trai_phai": "cao"}
    mota = {"trung_point_id": "Point ID lặp trong group", "thieu_skeleton": "thiếu hẳn một skeleton",
            "occ_va_out": "điểm vừa occluded vừa outside", "dao_trai_phai": "trái/phải theo ảnh bị đảo"}
    for (q, clip), fs in sorted(bao.items()):
        for a, b in gop_frame(fs):
            flag("dms", clip, f"{a}-{b}", q, muc[q], "Bài 3", mota[q])

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    import numpy as np
    from PIL import Image, ImageDraw

    images = {im["id"]: im for im in L["coco"]["images"]}
    for img, anns in L["anh"].items():
        size = (images[img]["width"], images[img]["height"])
        persons = [a for a in anns if L["ten_lop"][a["category_id"]] == "person"]
        belts = [a for a in anns if L["ten_lop"][a["category_id"]] == "seatbelt"]
        masks = {}
        for belt in belts:
            canvas = Image.new("1", size)
            draw = ImageDraw.Draw(canvas)
            for poly in belt.get("segmentation", []):
                if len(poly) >= 6 and len(poly) % 2 == 0:
                    draw.polygon(list(zip(poly[::2], poly[1::2])), fill=1)
            masks[belt["id"]] = np.asarray(canvas, dtype=bool)

        for person in persons:
            at = person.get("attributes", {})
            diagonal = [b for b in belts
                        if b.get("attributes", {}).get("part") == "diagonal"
                        and b.get("attributes", {}).get("seat") == at.get("seat")]
            if at.get("belt") == "fastened" and at.get("seat") and not any(
                    masks[b["id"]].any() for b in diagonal):
                flag("oms", img, f"ann={person['id']}", "thieu_mat_na", "cao", "Bài 2",
                     f"person belt=fastened, ghế {at['seat']} thiếu mặt nạ diagonal")

        # Kiểm mọi cổ tay Visible trong ảnh, kể cả tay người ở ghế bên cạnh.
        for belt in belts:
            if belt.get("attributes", {}).get("part") != "diagonal":
                continue
            hits = []
            for person in persons:
                for point in (10, 11):
                    p = L["pose"].get(person["id"], {}).get(point)
                    if not p or p["occluded"] != "0" or p["outside"] != "0":
                        continue
                    if p["x"] == "" or p["y"] == "":
                        continue
                    x, y = float(p["x"]), float(p["y"])
                    if 0 <= x < size[0] and 0 <= y < size[1] and masks[belt["id"]][int(y), int(x)]:
                        hits.append(f"person={person['id']} point={point} ({x:g},{y:g})")
            if hits:
                flag("oms", img, f"ann={belt['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                     "Cổ tay Visible nằm trong diagonal: " + "; ".join(hits))

        for i, first in enumerate(belts):
            a = masks[first["id"]]
            for second in belts[i + 1:]:
                b = masks[second["id"]]
                smaller = min(np.count_nonzero(a), np.count_nonzero(b))
                overlap = np.count_nonzero(a & b)
                if smaller and overlap / smaller > 0.30:
                    flag("oms", img, f"ann={first['id']};{second['id']}", "mat_na_trung", "cao", "Bài 2",
                         f"Giao {overlap}/{smaller} pixel = {overlap / smaller:.1%} diện tích mặt nạ nhỏ")

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    ten = L["ten_lop"]
    for img, anns in sorted(L["anh"].items()):
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            aid = a["id"]
            pts = L["pose"].get(aid, {})
            if not pts:
                flag("oms", img, f"ann={aid}", "thieu_pose", "cao", "Bài 4", "person không có skeleton pose")
                continue

            occ_out = sorted(p for p, r in pts.items()
                             if r.get("occluded") == "1" and r.get("outside") == "1")
            if occ_out:
                flag("oms", img, f"ann={aid}", "pose_occ_out", "cao", "Bài 4",
                     f"điểm {occ_out} vừa occluded=1 vừa outside=1")

            vis = sum(1 for r in pts.values()
                      if r.get("occluded") == "0" and r.get("outside") == "0" and r.get("x", "") != "")
            co_moc_dau = any(p in pts and pts[p].get("outside") == "0" for p in MOC_DAU)
            scopes = {r.get("scope", "").strip() for r in pts.values() if r.get("scope", "").strip()}
            if co_moc_dau and vis < NGUONG_POSE_VISIBLE and "UNCERTAIN_SCOPE" not in scopes:
                flag("oms", img, f"ann={aid}", "pose_thieu_scope", "cao", "Bài 4",
                     f"{vis}/17 điểm Visible < {NGUONG_POSE_VISIBLE} nhưng thiếu UNCERTAIN_SCOPE")

            dao = []
            for p_r, p_l, ten_cap in ((6, 7, "vai"), (12, 13, "hong")):
                if p_r in pts and p_l in pts:
                    rr, rl = pts[p_r], pts[p_l]
                    if rr.get("outside") == "0" and rl.get("outside") == "0" and rr.get("x", "") != "" and rl.get("x", "") != "":
                        if float(rl["x"]) >= float(rr["x"]):
                            dao.append(f"{ten_cap}: x({p_l})={rl['x']} >= x({p_r})={rr['x']}")
            if dao:
                flag("oms", img, f"ann={aid}", "pose_dao_lr", "cao", "Bài 4", "; ".join(dao))

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí."""
    pass

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống)."""
    pass

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    pass

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ)."""
    pass

# =====================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    L = nap_lo(a.lo)
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
