# Chỉ đọc mã nguồn gốc để đối chiếu, không thực thi thí nghiệm.
foreach ($ten in 'qa_chuyen','qa_bbsp','qa_lap_tu','qa_theo_doi','qa_thong_ke') {
    git show "c752eb3f1f43b11c11c70b96e7657ddc860b3b41:scripts/$ten.py"
}
