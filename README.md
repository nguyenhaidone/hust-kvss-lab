# KVSS Lab
## 1. Trả lời câu hỏi

### Câu hỏi 1: Interface trong hệ thống phân tán là gì? Tại sao cần phải có Interface khi triển khai các dịch vụ?
- **Interface** là tập hợp các quy ước chuẩn (cú pháp, ngữ nghĩa, phiên bản giao thức) để client và server có thể trao đổi thông tin một cách thống nhất.  
- Interface giúp:
  - Các hệ thống khác nhau có thể **tương tác được với nhau**.  
  - Tránh tình trạng "mạnh ai nấy làm".  
  - Đảm bảo khả năng **tương thích, mở rộng và bảo trì**.

---

### Câu hỏi 2: Ý nghĩa của mã trạng thái `201 CREATED`, `204 NO_CONTENT`, `404 NOT_FOUND`
- **201 CREATED**: Tạo mới thành công (ví dụ `PUT` với key chưa tồn tại).  
- **204 NO_CONTENT**: Xóa thành công, không có dữ liệu trả về (ví dụ `DEL` key tồn tại).  
- **404 NOT_FOUND**: Key không tồn tại trong hệ thống (ví dụ `GET` hoặc `DEL` một key chưa có).

---

### Câu hỏi 3: Nếu client không tuân thủ quy ước Interface (thiếu version `KV/1.0`), server sẽ phản hồi thế nào? Tại sao?
- Server trả về **426 UPGRADE_REQUIRED**.  
- Lý do: Việc quy định rõ ràng đảm bảo server chỉ chấp nhận client tuân thủ chuẩn, tránh sai lệch và lỗi giao tiếp.

---

### Câu hỏi 4: Quan sát bằng Wireshark – gói tin TCP được chia thế nào theo line-based protocol?
- TCP là **stream-based**, không giữ ranh giới thông điệp.  
- Thông điệp KVSS được phân tách nhờ ký tự xuống dòng (`\n`).  
- Một thông điệp có thể nằm trong 1 hoặc nhiều gói TCP segment.  
- Dùng tính năng **Follow TCP Stream** của Wireshark sẽ thấy toàn bộ hội thoại request–response.

---

### Câu hỏi 5: Nếu client gửi sai lệnh (ví dụ `KV/1.0 POTT user42 Alice`), server xử lý thế nào? Thể hiện đặc điểm gì?
- Server sẽ trả về **400 BAD_REQUEST**.  
- Đặc điểm thể hiện: Interface quy định **cú pháp bắt buộc** → nếu không tuân thủ, hệ thống phản hồi lỗi để đảm bảo tính thống nhất.

---

## 2. Cài đặt Source Code

### 2.1. Môi trường
- **Ngôn ngữ**: Python 3.9+ (hoặc ngôn ngữ khác tùy chọn, ở đây hướng dẫn Python).  
- **Hệ điều hành**: Ubuntu/Linux (khuyến nghị).  
- **Công cụ hỗ trợ test**:
  - `nc` hoặc `telnet` (gửi request thủ công).  
  - `Wireshark` (quan sát gói tin).  
### 2.2. Chạy source code
- Mở 2 terminal trên máy
- Ở 1 terminal, chạy:
```
python3 server.py
```
- Terminal còn lại, chạy:
```
python3 client.py
```
---

## 3. Bảng Test Case

| ID | Nhóm | Tên ca kiểm thử | Request (1 dòng) | Expected Response | Source |
|---:|:-----|:-----------------|:------------------|:------------------|:-------|
| 1 | A. Happy path | Tạo mới key | `KV/1.0 PUT user42 Alice` | `201 CREATED` | btth_ch1_tongquan_kientruc_vie |
| 2 | A. Happy path | Ghi đè key đã tồn tại | `KV/1.0 PUT user42 Bob` | `200 OK` | btth_ch1_tongquan_kientruc_vie |
| 3 | A. Happy path | Lấy giá trị tồn tại | `KV/1.0 GET user42` | `200 OK Bob` | btth_ch1_tongquan_kientruc_vie |
| 4 | A. Happy path | Xóa key tồn tại | `KV/1.0 DEL user42` | `204 NO_CONTENT` | btth_ch1_tongquan_kientruc_vie |
| 5 | A. Happy path | Thống kê hệ thống | `KV/1.0 STATS` | `200 OK keys=<n> uptime=<Xs> [served=<m>]` | btth_ch1_tongquan_kientruc_vie |
| 6 | A. Happy path | Thoát phiên | `KV/1.0 QUIT` | `200 OK bye` | btth_ch1_tongquan_kientruc_vie |
| 7 | B. Lỗi cú pháp/tham số | GET key không tồn tại | `KV/1.0 GET no_such_key` | `404 NOT_FOUND` | btth_ch1_tongquan_kientruc_vie |
| 8 | B. Lỗi cú pháp/tham số | PUT thiếu value | `KV/1.0 PUT user42` | `400 BAD_REQUEST` | btth_ch1_tongquan_kientruc_vie |
| 9 | B. Lỗi cú pháp/tham số | DEL thiếu key | `KV/1.0 DEL` | `400 BAD_REQUEST` | btth_ch1_tongquan_kientruc_vie |
|10 | B. Lỗi cú pháp/tham số | Key có khoảng trắng | `KV/1.0 PUT "bad key" value` | `400 BAD_REQUEST` | btth_ch1_tongquan_kientruc_vie |
|11 | B. Lỗi cú pháp/tham số | Sai lệnh (typo) | `KV/1.0 POTT user42 Alice` | `400 BAD_REQUEST` | btth_ch1_tongquan_kientruc_vie |
|12 | C. Phiên bản/giao thức | Thiếu tiền tố phiên bản | `PUT user42 Alice` | `426 UPGRADE_REQUIRED` | btth_ch1_tongquan_kientruc_vie |
|13 | C. Phiên bản/giao thức | Sai phiên bản | `KV/2.0 PUT user42 Alice` | `426 UPGRADE_REQUIRED` | btth_ch1_tongquan_kientruc_vie |
|14 | D. Idempotent/biên | DEL key không tồn tại | `KV/1.0 DEL user42` | `404 NOT_FOUND` | btth_ch1_tongquan_kientruc_vie |

