# Đối chiếu tài liệu với bản paper r2

Cập nhật 27/12/2026 từ bảng rà của Vy. Số trong ngoặc vuông ứng với References trong bản Word. Bảng này ghi phạm vi sử dụng cho từng nguồn. Không dùng các tài liệu này làm bằng chứng thay cho số liệu pilot.

| Số | Nguồn | Nội dung được sử dụng và giới hạn |
|---|---|---|
| [1] | [Amalfitano et al., ACM Computing Surveys, Art. 58](https://iris.uniroma1.it/retrieve/b3f513f8-8186-4e56-aa3b-948566c172fe/Amalfitano_Artificial-intelligence_2023.pdf) | §5.1.5, PS-RQ5 ghi 20 nghiên cứu thứ cấp, tổng 807 lượt nghiên cứu sơ cấp, 710 công trình duy nhất. Bài chỉ cần số 20. DOI 10.1145/3616372. |
| [2] | [Wang et al., IEEE TSE 50(4), 911–936](https://doi.org/10.1109/TSE.2024.3368208) | 102 nghiên cứu. Không gán tỷ lệ 63% cho riêng sinh test và sửa lỗi. |
| [3] | [Haroon et al., arXiv v2](https://arxiv.org/abs/2603.23443v2) | 10 LLM, 24.459 biến thể. Sau thay đổi ngữ nghĩa, tỷ lệ pass là 67,7%. Hơn 99% test fail trên mã mới pass trên mã gốc và đi qua vùng sửa. Khác NEUTRAL của nhóm. |
| [4] | [J. Lindh và F. Björk, Mid Sweden University, 2024](https://www.diva-portal.org/smash/get/diva2%3A1882328/FULLTEXT01.pdf) | Đã mở toàn văn, đối chiếu trang bìa và tóm tắt. Giữ thứ tự trên bìa. Dùng cho khả năng hiểu test và coverage. Không quy kết smell cụ thể. |
| [5] | [Karhu et al.](https://arxiv.org/abs/2504.04921) | Tổng quan về ứng dụng AI trong kiểm thử công nghiệp. Không gán nhận định về AST, CFG hay slicing. |
| [6] | [Alakmeh et al., ICPC](https://doi.org/10.1145/3794763.3794804) | Nghiên cứu về hành vi người dùng AI, 21 người. Không suy rộng thành bằng chứng rationale giúp mô hình. |
| [7] | [Falleri et al., GumTree](https://doi.org/10.1145/2642937.2642982) | Bối cảnh tree differencing. Không tuyên bố thắng công cụ này. |
| [8] | [Fluri et al., ChangeDistiller](https://doi.org/10.1109/TSE.2007.70731) | Đối chiếu cách biểu diễn thay đổi, không phải baseline đã chạy. |
| [9] | [Peruma et al., tsDetect](https://pure.etsmtl.ca/en/publications/tsdetect-an-open-source-test-smells-detection-tool/) | Nguồn định nghĩa cho Java. Detector của nhóm điều chỉnh cho Python. |
| [10] | [Wang et al., PyNose](https://stairs.ics.uci.edu/papers/2021/PyNose_A_Test_Smell_Detector_For_Python.pdf) | Nguồn tham khảo Python. Con số 11 loại kiểm tra và 4 loại báo cáo thuộc detector của nhóm. |
