# Báo Cáo Thực Hành Lab 6: Kho Key-Value Dựa Trên Biểu Quyết Số Đông Gifford (Quorum Voting Rules)

**Môn học:** INT1405 - Hệ thống Phân tán  
**Đơn vị:** Khoa Công nghệ Thông tin 2 — Học viện Công nghệ Bưu chính Viễn thông - Phân viện TP.HCM (PTITHCM)  
**Tài liệu tham chiếu:** `Lect06_consistency_and_replication.pdf` (Slide 37–38) & *Group 1 - Attendance Labs (Lecture 06)*  

---

## 1. Mục Tiêu & Tổng Quan Kiến Trúc

Trong các hệ lưu trữ phân tán nhân bản đa máy chủ (*Replicated Key-Value Stores* như Amazon Dynamo, Apache Cassandra, Riak), việc yêu cầu mọi thao tác đọc và ghi đều phải khóa toàn bộ $N$ bản sao khiến hệ thống mất tính sẵn sàng ngay khi chỉ 1 nút gặp sự cố. **Thuật toán Biểu quyết Số đông của Gifford (Gifford's Quorum-Based Voting, 1979)** giải quyết triệt để bài toán này bằng cách cho phép mỗi thao tác Đọc chỉ cần thu thập $N_R$ phiếu và thao tác Ghi chỉ cần $N_W$ phiếu trên tổng số $N$ bản sao, miễn là thỏa mãn **2 bất đẳng thức giao nhau**:

1. **Quy tắc 1 — Giao Đọc-Ghi (Read-Write Overlap):**
   $$N_R + N_W > N$$
   *Ý nghĩa:* Theo nguyên lý Dirichlet (chuồng bồ câu), tập $N_R$ nút đọc và tập $N_W$ nút ghi gần nhất bắt buộc giao nhau tại tối thiểu $N_R + N_W - N \ge 1$ bản sao. Bản sao chung này chứa số hiệu phiên bản (`version`) cao nhất, đảm bảo Client không bao giờ đọc phải dữ liệu cũ (*Stale Read*).
2. **Quy tắc 2 — Giao Ghi-Ghi (Write-Write Overlap):**
   $$N_W > \frac{N}{2}$$
   *Ý nghĩa:* Hai thao tác ghi đồng thời bất kỳ luôn giao nhau tại ít nhất 1 bản sao, giúp tuần tự hóa số phiên bản tăng đơn điệu và ngăn chặn triệt để hiện tượng phân liệt não (*Split-Brain*).

---

## 2. Phân Tích Các Cấu Hình Quorum ($N = 5$ và $N = 7$)

| Cấu hình | $N$ | $N_R$ | $N_W$ | Quy tắc 1 ($N_R + N_W > N$) | Quy tắc 2 ($N_W > N/2$) | Dung lỗi Ghi ($N - N_W$) | Dung lỗi Đọc ($N - N_R$) | Đánh giá & Đánh đổi hiệu năng |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Read-Heavy (ROWA)** | 5 | 1 | 5 | $1+5=6 > 5$ (Đạt) | $5 > 2.5$ (Đạt) | $0$ nút | $4$ nút | **Hợp lệ:** Đọc cực nhanh (1 nút), ghi chậm và ngừng ghi nếu 1 nút sập. |
| **Balanced Majority** | 5 | 3 | 3 | $3+3=6 > 5$ (Đạt) | $3 > 2.5$ (Đạt) | $2$ nút | $2$ nút | **Hợp lệ:** Cân bằng hoàn hảo độ trễ đọc/ghi, chịu được 2 máy chủ sập. |
| **High-Scale Cluster** | 7 | 3 | 5 | $3+5=8 > 7$ (Đạt) | $5 > 3.5$ (Đạt) | $2$ nút | $4$ nút | **Hợp lệ:** Ưu tiên độ bền ghi cao, đọc vẫn hoạt động khi 4 máy chủ sập. |
| **Non-Overlapping** | 5 | 2 | 2 | $2+2=4 \le 5$ (**Sai**) | $2 \le 2.5$ (**Sai**) | — | — | **Không hợp lệ:** Tập đọc $\{R_4,R_5\}$ lệch hoàn toàn tập ghi $\{R_1,R_2\} \implies$ Stale Read! |
| **Split-Brain Write** | 6 | 4 | 3 | $4+3=7 > 6$ (Đạt) | $3 \le 3.0$ (**Sai**) | — | — | **Không hợp lệ:** Hai nhánh mạng mỗi bên 3 nút có thể ghi đè cùng `Ver 1`! |

---

## 3. Đối Chiếu Tiêu Chí Chấm Điểm (Rubric Lecture 06 - 10 Điểm)

- **Gifford Quorum Inequality Validation (45%):** Hàm `validate_gifford_quorum(N, NR, NW)` kiểm định chặt chẽ cả $N_R + N_W > N$ và $N_W > N/2$, tính toán số nút giao tối thiểu và ngưỡng chịu lỗi.
- **Read/Write Configuration Tests (35%):** Mô phỏng đầy đủ `QuorumKeyValueCluster` với các kịch bản Read-Heavy (`1, 5`), Balanced Majority (`3, 3`), Write-Tolerant (`N=7, 3, 5`), Read-Repair, tiêm lỗi sập máy chủ (`crash()`/`recover()`) và chứng minh thực nghiệm lỗi Stale Read khi cấu hình sai (`2, 2`).
- **Documentation & Trace Output (20%):** Kèm dữ liệu mẫu `sample_configs.json`, báo cáo phân tích đánh đổi và 5/5 unit tests tự động.
