# Chương 06 / Bài giảng 06 (Lecture 06): Quorum-Based Key-Value Store (Gifford's Voting Rules Validator)

## (A) THÔNG TIN TRƯỜNG, HỌC PHẦN VÀ SINH VIÊN

| Hạng mục | Thông tin chi tiết |
| :--- | :--- |
| **Trường / Học viện** | Học viện Công nghệ Bưu chính Viễn thông - Phân viện Thành phố Hồ Chí Minh (PTITHCM) |
| **Khoa** | Khoa Công nghệ Thông tin 2 |
| **Môn học phần** | `INT1405` - Hệ thống Phân tán (*Distributed Systems*) |
| **Giảng viên hướng dẫn** | Thầy Lê Hà Thanh (`lehathanh@ptithcm.edu.vn`) |
| **Mã sinh viên** | `N23DCCN024` |
| **Họ và tên** | **Trần Lê Quang Hữu** |
| **Email trường cấp** | `n23dccn024@student.ptithcm.edu.vn` |

---

## (B) MÔ TẢ BÀI TẬP, HƯỚNG DẪN CÀI ĐẶT - THỰC THI VÀ HÌNH ẢNH MINH CHỨNG

### 1. Thông tin & Mô tả bài tập
- **Thuộc chương / bài giảng:** **Chương 06 / Bài giảng 06 (Lecture 06)**
- **Phân nhóm bài tập:** Group 1 - Attendance Labs (Bài tập tính điểm chuyên cần)
- **Tên bài tập:** **Quorum-Based Key-Value Store (Gifford's Voting Rules Validator)**
- **Mô tả yêu cầu kỹ thuật cốt lõi:**
  Hiện thực bộ kiểm định bất đẳng thức biểu quyết số đông của Gifford ($N_R + N_W > N$ và $N_W > N/2$) kết hợp kho lưu trữ Key-Value phân tán đa phiên bản trên $N$ bản sao. Thực nghiệm và đối chiếu cấu hình thiên đọc (**Read-Heavy** $N_R=1, N_W=5$), cấu hình cân bằng đa số (**Balanced Majority** $N_R=3, N_W=3$), cấu hình chịu lỗi cao ($N=7, N_R=3, N_W=5$), kịch bản sập máy chủ và chứng minh thực nghiệm lỗi đọc dữ liệu cũ (*Stale Read*) / phân liệt não (*Split-Brain*) khi vi phạm bất đẳng thức Quorum.

#### Thang điểm đánh giá theo chuẩn của Giảng viên (Grading Rubric - 100%):
| Tiêu chí đánh giá | Trọng số | Nội dung kiểm chứng đạt được |
| :--- | :---: | :--- |
| **Gifford Quorum Inequality Validation** | `45%` | Kiểm định chính xác hai điều kiện giao nhau `NR + NW > N` (Read-Write) và `NW > N/2` (Write-Write). |
| **Read/Write Configuration Tests** | `35%` | Thực nghiệm đầy đủ các cấu hình Read-Heavy, Balanced, Write-Tolerant, Read-Repair và khả năng chịu lỗi nút sập. |
| **Documentation & Trace Output** | `20%` | Vết thực thi console rõ ràng từ dữ liệu mẫu `sample_configs.json` và phân tích đánh đổi hiệu năng. |

---

### 2. Danh mục Mã nguồn, Dữ liệu mẫu & Báo cáo trong thư mục
| Tệp / Thư mục | Vai trò & Nội dung |
| :--- | :--- |
| `quorum_validator.py` | Trình kiểm định bất đẳng thức Gifford và mô phỏng cụm lưu trữ `QuorumKeyValueCluster`. |
| `sample_configs.json` | Dữ liệu mẫu 5 kịch bản cấu hình cụm bản sao hợp lệ và không hợp lệ. |
| `test_quorum.py` | 5 ca kiểm thử tự động kiểm tra bất đẳng thức, Read-Repair, giới hạn chịu lỗi sập nút và Stale Read. |
| `report.md` | Báo cáo phân tích toán học nguyên lý giao nhau Gifford và bảng đánh đổi độ trễ vs độ tin cậy. |
| `screenshots/execution_result.png` | Ảnh chụp màn hình minh chứng chương trình và bộ kiểm thử đã chạy thành công. |

---

### 3. Hướng dẫn Cài đặt và Thực thi (Chạy) Chương trình

#### Yêu cầu môi trường:
- **Ngôn ngữ:** Python `3.10+` (đã kiểm thử thực tế trên **Python 3.13**).
- **Thư viện:** Chỉ sử dụng **100% thư viện chuẩn của Python** (*Python Standard Library*), **không** cần cài đặt bất kỳ gói `pip` bên ngoài nào để chạy chương trình và bộ test.

#### Các bước cài đặt & chạy chương trình:
1. **Clone kho mã nguồn từ Git:**
   ```bash
   git clone https://github.com/codebangcontim/INT1405-Chuong06-Quorum-Voting.git
   cd INT1405-Chuong06-Quorum-Voting
   ```
2. **Thực thi chương trình mô phỏng & kiểm thử tự động:**
   ```powershell
   # Chạy trình kiểm định bất đẳng thức Quorum Gifford & mô phỏng kho Key-Value
   python quorum_validator.py

   # Chạy 5 ca kiểm thử tự động
   python -m unittest test_quorum.py
   ```

---

### 4. Hình ảnh Chụp màn hình Minh chứng Chương trình Đã Chạy

![Ảnh chụp màn hình kết quả chạy chương trình Chương 06 / Bài giảng 06 (Lecture 06)](./screenshots/execution_result.png)

---

> Xem thêm phân tích lý thuyết chuyên sâu, sơ đồ kiến trúc và lời giải các câu hỏi ôn tập cuối bài giảng tại tệp [report.md](./report.md).
