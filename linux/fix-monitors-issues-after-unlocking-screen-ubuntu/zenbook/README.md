# ZenBook: tự khôi phục layout 3 màn hình

Dành cho ZenBook (Intel i915, X11, GNOME 42). Bản ở thư mục cha dành cho Legion (NVIDIA).

## Lỗi

Màn nối qua bộ chuyển USB-C sang HDMI (`DP-1`) đôi khi bị hạ băng thông và mất chế độ 1920x1080
(148,5 MHz). GNOME không dùng được layout đã lưu nên xếp cả 3 màn thành một hàng ngang, `DP-1` còn
1680x1050.

Bộ chuyển có thể là `DP-1` hoặc `DP-2`, tùy cắm vào cổng USB-C nào. Script tự nhận cổng đang dùng; tài
liệu này gọi chung là `DP-1`.

## Cách sửa

`restore_monitors.py` thêm chế độ `1080rb` (1920x1080, 138,5 MHz) cho `DP-1` rồi áp lại layout đang
lưu trong `~/.config/monitors.xml`. Nếu băng thông tụt thêm nên `1080rb` cũng bị từ chối, script dùng
`1080p50` (1920x1080 ở 50 Hz, 115,5 MHz):

- Sau khi mở khóa, đợi GNOME yên 2 giây rồi sửa cả độ phân giải lẫn vị trí. `DP-1` đen khoảng 6-8 giây.
- Không sửa layout khi đang khóa: `HDMI-1` chập chờn liên tục lúc màn ngủ, sửa theo từng lần làm script
  và GNOME giành nhau và đường truyền yếu dần (25/12/2026: 13 lượt trong 15 phút, 8 lượt hỏng).
- Từ 30 giây sau khi mở khóa: chỉ sửa khi `DP-1` không còn 1920x1080, để không giành lại lúc đổi vị
  trí màn trong Settings. Layout mới được dùng sau khi bấm "Keep Changes".
- Khi đang khóa, nếu màn bị sáng lên lại trong lúc GNOME muốn tắt: chờ 5 giây rồi tắt lại, tối đa
  một lần mỗi lần khóa để tránh nháy liên tục.
- Chọn layout đã lưu theo cả tên cổng lẫn số serial của màn, vì `monitors.xml` giữ riêng một layout cho
  mỗi cách cắm (hai màn ngoài đổi cáp cho nhau là layout khác). Cách cắm chưa có layout thì log ghi
  `no layout for ...`: xếp màn trong Settings rồi bấm "Keep Changes".
- Không làm gì khi màn đang ngủ hoặc không đủ cả 3 màn. Sửa hỏng 3 lần liên tiếp thì dừng tới lần
  khóa/mở khóa sau.

## Đừng bấm "Keep Changes" khi `DP-1` đang 1680x1050

Vị trí lỗi sẽ đè lên layout đúng và script khôi phục theo vị trí lỗi đó (30/12/2026: màn 3 lệch xuống
112 px). GNOME giữ bản ngay trước đó ở `~/.config/monitors.xml~`, có thể lấy lại từ đây.

## Bộ chuyển mất hình dù máy báo bình thường

GNOME hạ `DP-1` xuống 1680x1050 rồi script đổi lại ngay thì bộ chuyển có thể ngừng xuất hình, trong khi
`xrandr` vẫn báo đúng độ phân giải và link `Good` (25/12/2026). Tắt `DP-1` 4 giây rồi bật lại thì có
hình, nên script tắt `DP-1` 4 giây trước khi đổi chế độ của nó. Máy không thấy được đoạn bộ chuyển → màn:
nếu vẫn "No signal" thì kiểm tra cáp HDMI ở cả hai đầu.

## Khi đường truyền yếu dần

Mỗi lần đổi chế độ thất bại có thể làm đường truyền của `DP-1` tụt thêm (25/12/2026: sau vài lần thử
liên tiếp chỉ còn 1280x800). Vì vậy script:

- Xem cả `link-status`: đúng độ phân giải mà link `Bad` thì vẫn tính là hỏng, vì màn có thể đang đen.
- Bỏ hẳn chế độ mà đường truyền không tải nổi (không tính lần hỏng do GNOME chen vào), theo thứ tự `1080rb` → `1080p50` → chế độ lớn nhất driver còn cho dùng.
- Chỉ thử lại 60 Hz khi driver cho dùng lại 1920x1080 gốc, tức là đường truyền đã hồi phục.

Muốn về lại 60 Hz: rút bộ chuyển USB-C, chờ 5 giây rồi cắm lại (đã chạy được 25/12/2026).

## Giới hạn: màn vẫn sáng khi khóa máy

Khoảng 10 giây sau khi các màn tắt, màn cắm HDMI trực tiếp (`HDMI-1`) tự ngắt kết nối 0,6 giây rồi
nối lại (đo 24/12/2026). GNOME sắp xếp lại layout và làm sáng cả 3 màn, nên lần tắt lại của script
chỉ giữ tối được khoảng 12 giây. Muốn hết hẳn phải chặn từ màn HDMI, ví dụ tắt chế độ ngủ sâu trong
menu của màn.

## Cài đặt

```bash
systemctl --user enable --now "$PWD/zenbook-monitors.service"
```

## Xem log, tạm dừng, gỡ

```bash
journalctl --user -u zenbook-monitors.service -f
systemctl --user stop zenbook-monitors.service
systemctl --user disable --now zenbook-monitors.service
```
