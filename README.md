# Đề tài 7 – Hệ thống quản lý ngân hàng câu hỏi

Ứng dụng desktop (Python + Tkinter) giúp quản lý câu hỏi theo môn, chủ đề, mức độ và
tạo đề kiểm tra ngẫu nhiên, chấm điểm, thống kê kết quả.

## 1. Yêu cầu môi trường

- Python 3.9 trở lên
- Tkinter (đi kèm Python trên Windows)

## 2. Cài đặt

Tkinter có sẵn trong bản Python trên Windows. Các thư viện trong
`requirements.txt` chỉ cần khi làm chức năng nâng cao như xuất DOCX.

## 3. Chạy ứng dụng

```powershell
py -m src.main
```

Chạy lệnh trong thư mục gốc của dự án. Nếu máy nhận lệnh `python`, cũng có thể
dùng `python -m src.main`.

Lần chạy đầu tiên, chương trình tạo ba tài khoản mẫu trong `data/accounts.json`:

| Quyền | Tên đăng nhập | Mật khẩu |
| --- | --- | --- |
| Admin | `admin` | `admin123` |
| Giảng viên | `giangvien` | `giangvien123` |
| Sinh viên | `sinhvien` | `sinhvien123` |

Nên đổi mật khẩu mẫu bằng menu **Tệp → Đổi mật khẩu** sau khi đăng nhập.
Admin thêm tài khoản trong trang **Tài khoản** bằng cách nhập tên đăng nhập và
chọn quyền. Mật khẩu ban đầu của tài khoản mới là `123456`.
Người dùng phải đổi mật khẩu này ở lần đăng nhập đầu trước khi vào màn hình chính.
Tài khoản đã tồn tại trước thay đổi này không bị yêu cầu đổi mật khẩu. Admin cũng
có thể xóa tài khoản trong trang **Tài khoản**. Giảng viên và
admin có thể quản lý câu hỏi, tạo đề và xuất đề/đáp án ra file TXT. Sinh viên
thấy danh sách đề ở trang **Làm bài**, nộp bài rồi xem kết quả của chính mình.

Để thử luồng đầy đủ: đăng nhập bằng `giangvien`, thêm câu hỏi nếu ngân hàng chưa
đủ, mở trang **Tạo đề**, chọn môn/chủ đề và nhập số câu theo mức độ. Sau khi tạo,
đề nằm ở trang **Đề đã tạo**. Đăng xuất, đăng nhập bằng `sinhvien`, chọn đề ở
trang **Làm bài**, trả lời và nhấn **Nộp bài và chấm điểm**. Chọn kết quả để xem
biểu đồ tỷ lệ đúng theo chủ đề.

Ngân hàng mẫu nằm ở `data/samples/question_bank_sample.json`. Khi tạo đề hoặc
nộp bài, ứng dụng lưu dữ liệu đang làm việc vào `data/question_bank.json`.
Khi sửa câu hỏi, dùng **Tệp → Lưu** để ghi thay đổi.

## 4. Cấu trúc thư mục

```
De Tai So 7/
├── src/                  # Mã nguồn
│   ├── main.py           # Điểm khởi động ứng dụng
│   ├── models/           # Lớp dữ liệu (Subject, Topic, Question, Exam, Result...)
│   ├── views/            # Giao diện Tkinter (Treeview, Editor, form tạo đề, Canvas)
│   ├── controllers/      # Điều phối giữa view và service
│   ├── services/         # Nghiệp vụ (CRUD, tạo đề, chấm điểm, xuất file)
│   └── utils/            # Tiện ích đọc/ghi JSON
├── data/                 # Dữ liệu lưu trữ
│   └── samples/          # Dữ liệu JSON mẫu
├── exports/              # Đề & đáp án được xuất ra
├── docs/                 # Báo cáo và thiết kế lớp
├── tests/                # Kiểm thử
├── assets/               # Ảnh, icon...
├── requirements.txt
└── README.md
```

## 5. Chức năng chính

- CRUD ngân hàng câu hỏi (môn / chủ đề / câu hỏi / phương án)
- Kiểm tra nội dung và đáp án
- Tạo đề theo ma trận mức độ bằng `random.sample()`
- Trộn thứ tự câu và phương án với `seed` (tái lập được)
- Chấm điểm và thống kê theo chủ đề
- **Nâng cao:** Custom QuestionEditor, tái lập đề theo seed, xuất đề & đáp án ra file

## 6. Kiểm thử

Chạy từ thư mục gốc dự án:

```powershell
py -X utf8 -m unittest discover -s tests
py -X utf8 -m tests.test_validation_storage
py -X utf8 -m tests.test_import_txt
py -X utf8 -m tests.test_exam_generator
```

## 7. Nhóm thực hiện

| Thành viên        | Nhiệm vụ                                                     |
| ----------------- | ------------------------------------------------------------ |
| Lê Đạt Tuấn Kiệt  | Mô hình dữ liệu hướng đối tượng (entities)                   |
| Nguyễn Lê Chi Bảo | CRUD, kiểm tra dữ liệu (validation), đọc/ghi JSON            |
| Trương Hoài Bảo   | Sinh đề (sample + seed), trộn câu/phương án, xuất đề & đáp án |

> Phần soạn báo cáo và kiểm thử do cả ba thành viên cùng thực hiện.
