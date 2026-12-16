"""Phần BỔ SUNG từ điển từ khóa (vòng 2), được tao_tu_khoa.py gộp vào danh sách gốc.

Nguồn bổ sung: cách người dân hay hỏi trên các trang hỏi đáp BHYT (BHXH Việt Nam, Thư viện pháp luật,
LuatVietnam, Vinmec...) và các câu hệ thống trả lời sai khi chạy cong_cu/cham_diem.py.

THEM_CACH_NOI:  {từ khóa đã có: ('cách nói khác thêm, cách nhau bằng ;', 'vị trí gán tay thêm')}
TU_KHOA_MOI:    các từ khóa mới (tu_khoa, cach_noi_khac, lien_quan_toi, vị trí gán tay)
"""

THEM_CACH_NOI = {
    # ---- đối tượng ----
    'học sinh, sinh viên': ('sinh viên năm nhất; tân sinh viên; học sinh cấp 3; học sinh tiểu học; học trường; đang học; học viên; sinh viên đại học; sinh viên cao đẳng', ''),
    'trẻ em dưới 6 tuổi': ('con tôi mới; bé 3 tuổi; bé 2 tuổi; đủ 6 tuổi; 6 tuổi; trẻ sơ sinh; mới sinh; con mới đẻ; trẻ con; con nít; em bé mới sinh', ''),
    'hộ nghèo': ('nhà nghèo; thuộc hộ nghèo; sổ hộ nghèo; nghèo đa chiều', ''),
    'hộ cận nghèo': ('nhà cận nghèo; sổ cận nghèo', ''),
    'người lao động': ('hợp đồng 1 tháng; hợp đồng thời vụ; hợp đồng ngắn hạn; người làm thuê; làm công ty; đi làm; nhân viên văn phòng; công nhân viên', ''),
    'người sử dụng lao động': ('chủ công ty; sếp; giám đốc công ty; đơn vị sử dụng lao động; cơ quan nơi làm việc; chủ cơ sở', ''),
    'cán bộ, công chức, viên chức': ('giáo viên; cô giáo; thầy giáo; bác sĩ bệnh viện công; làm nhà nước; công chức nhà nước', ''),
    'người hưởng lương hưu': ('tiền hưu; hưởng lương hưu; trợ cấp mất sức lao động; mất sức lao động', ''),
    'người có công với cách mạng': ('thân nhân liệt sĩ; vợ liệt sĩ; con liệt sĩ; bố mẹ liệt sĩ; bà mẹ việt nam anh hùng; người hoạt động kháng chiến; chất độc da cam; nhiễm chất độc hóa học', ''),
    'hộ gia đình': ('cả nhà; 4 người; 5 người; 3 người; nhiều người trong nhà; tổng tiền; mua cho bố mẹ; mua cho vợ con; cùng hộ khẩu; cùng sổ hộ khẩu', ''),
    'nhóm tự đóng': ('làm tự do; lao động tự do; buôn bán; bán hàng; không có công ty; không đi làm; xuất khẩu lao động; ở nhà nội trợ; nội trợ; nghề tự do; chạy xe ôm; chạy grab; không thuộc diện nào; chưa thuộc diện nào; mua cá nhân; mua lẻ; theo cá nhân; không cần mua cả hộ', ''),
    'người nước ngoài': ('người nước ngoài học tập; sinh viên nước ngoài; học bổng nhà nước', ''),
    'người cao tuổi': ('70 tuổi; 80 tuổi; trợ cấp tuất; người già yếu; cụ già', ''),
    'quân đội, công an': ('học viên công an; học viên quân đội; trường công an; trường quân đội; hạ sĩ quan; binh sĩ; cơ yếu; người làm cơ yếu', ''),
    'thuộc nhiều đối tượng': ('vừa là; vừa đi học vừa đi làm; sinh viên đi làm thêm; đi làm thêm; vừa thuộc; được hưởng mức nào; hưởng theo đối tượng nào; hưởng theo thẻ nào', ''),
    # ---- đóng ----
    'mức đóng': ('mỗi năm đóng bao nhiêu; một năm đóng bao nhiêu; trừ lương bao nhiêu; bị trừ bao nhiêu; bao nhiêu phần trăm lương; đóng mấy phần trăm; tiền bảo hiểm; tiền bảo hiểm y tế tính theo; tính theo lương; tính trên lương', ''),
    'tiền lương làm căn cứ đóng': ('lương cao nhất; mức lương tối đa; tối đa để tính; lương đóng bảo hiểm; mức lương đóng', '14.5'),
    'giảm trừ mức đóng': ('người cuối; người thứ 2; người thứ 3; người thứ 4; người thứ 5; người thứ nhất; giảm cho người sau', ''),
    'phương thức đóng': ('đóng 1 lần cho cả năm; một lần cả năm; theo tháng hay theo năm; bao lâu một lần; mấy tháng đóng một lần; đóng mấy lần', ''),
    'thời hạn đóng': ('chậm nhất là ngày nào; ngày cuối cùng của tháng; hạn nộp', ''),
    'chậm đóng': ('trễ hạn; đóng trễ hạn; sau hạn; chưa đóng đủ; nợ bhyt; công ty nợ; nợ đóng', ''),
    'trốn đóng': ('đăng ký lương thấp; lương thấp hơn; khai thấp lương; không lập danh sách; không tham gia cho nhân viên', ''),
    # ---- thẻ ----
    'thẻ điện tử': ('app; ứng dụng trên điện thoại; trên điện thoại; xài điện thoại; dùng điện thoại; bản điện tử; thẻ trên vneid; thẻ trên vssid', ''),
    'giá trị sử dụng của thẻ': ('thẻ có giá trị từ khi nào; giá trị từ ngày nào; dùng từ khi nào; dùng được ngay không; phải chờ; có phải chờ; lần đầu; năm nhất; từ ngày nào; bao lâu mới dùng được; có giá trị từ khi nào; có hiệu lực từ khi nào', ''),
    'thẻ hết hạn': ('không tiếp tục tham gia; còn dùng được không; còn xài được không; hết hạn hôm qua; không còn giá trị; sửa thông tin bằng bút; bị sửa chữa', ''),
    'tham gia liên tục': ('5 năm; đủ 5 năm; năm năm liên tục; quên đóng; ngắt quãng; 90 ngày; quá 3 tháng', ''),
    'cấp thẻ': ('lập danh sách; danh sách tham gia; nhận thẻ; được cấp thẻ', ''),
    'cấp lại thẻ': ('mất ví; rơi thẻ; thẻ bị mất; bị mất', ''),
    'đổi thẻ': ('thẻ nát; nát; đổi thẻ mới; in lại thẻ; sai họ tên; sai giới tính; sai địa chỉ', ''),
    'mã số bảo hiểm y tế': ('2 mã số; hai mã số; mấy mã số; mã số bảo hiểm xã hội; mã số bhxh', ''),
    'thu hồi thẻ': ('cấp trùng; bị trùng thẻ; gian lận cấp thẻ', ''),
    'tạm giữ thẻ': ('lấy thẻ của; thẻ của em; thẻ của anh; thẻ của chị; dùng ké thẻ; mượn thẻ người nhà; lấy lại thẻ; giữ thẻ', ''),
    # ---- hưởng ----
    'phạm vi được hưởng': ('trả cho những gì; được trả những gì; bảo hiểm có trả tiền; có trả tiền; có được bảo hiểm trả; được bảo hiểm trả không; có được trả không; trả tiền không', ''),
    'mức hưởng': ('hưởng mấy phần trăm; trả hết không; trả đủ không; được trả đủ; hưởng đủ; miễn phí hoàn toàn; được trả mấy; bảo hiểm trả bao nhiêu; bao nhiêu phần', ''),
    'cùng chi trả': ('trả thêm; phải trả thêm bao nhiêu; mình phải trả; tự trả bao nhiêu; phần chênh lệch; tiền chênh lệch', ''),
    'khám trái tuyến': ('lên thẳng; tự lên; khám ở tỉnh khác; tỉnh khác; khác tỉnh; khám ngoài tỉnh; không có giấy chuyển; không giấy chuyển viện; vượt tuyến lên', ''),
    'cấp chuyên sâu': ('hà nội; bệnh viện bạch mai; chợ rẫy; tuyến trên; lên tuyến trên; bệnh viện lớn ở thành phố; viện k; bệnh viện chuyên khoa', ''),
    'cấp cứu': ('tai nạn giao thông; nguy hiểm tính mạng; khẩn cấp; đi viện gấp; cấp cứu xong; bệnh viện gần nhất; đột quỵ', ''),
    'khám thai': ('sắp đẻ; đẻ mổ; sinh mổ; đẻ thường; vợ sắp sinh; đi sinh', ''),
    'bệnh hiếm, bệnh hiểm nghèo': ('bệnh tim; mổ tim; chạy thận; suy thận; ghép tạng; ung bướu; cần phẫu thuật; bệnh cần phẫu thuật', ''),
    'thay đổi nơi tạm trú': ('ở trọ; thuê trọ; ở trọ trên thành phố; đi làm xa nhà; học trên thành phố; nơi lưu trú; chuyển nhà', ''),
    'khám sức khỏe định kỳ': ('khám sức khỏe để; giấy khám sức khỏe; khám sức khỏe lấy giấy; khám sàng lọc miễn phí', ''),
    'thiết bị y tế thay thế': ('đeo kính; nạng; xe lăn; mắt kính; làm răng; cắt kính cận', ''),
    'hỗ trợ sinh sản': ('đặt vòng tránh thai; tránh thai; triệt sản; thụ tinh nhân tạo', ''),
    'xét nghiệm thai': ('adn thai nhi; xét nghiệm adn; biết trai hay gái', ''),
    'dịch vụ thẩm mỹ': ('nâng ngực; hút mỡ; xăm; tiêm filler; căng da; độn cằm', ''),
    'tật khúc xạ': ('mổ mắt; lé; mắt lé', ''),
    'nghiện ma túy': ('cai nghiện rượu; nghiện', ''),
    'điều dưỡng, an dưỡng': ('trung tâm điều dưỡng; viện điều dưỡng; viện dưỡng lão', ''),
    'thuốc': ('xét nghiệm máu; chụp x quang; chụp ct; siêu âm; tiền giường; tiêm thuốc', ''),
    # ---- khám chữa bệnh ----
    'nơi đăng ký khám chữa bệnh ban đầu': ('khám ban đầu ở đâu; cơ sở khám chữa bệnh ban đầu; chỗ đăng ký khám; nơi ghi trên thẻ', '2.5'),
    'đổi nơi đăng ký khám': ('chuyển chỗ khám; đổi chỗ khám; 15 ngày đầu quý; đầu quý; đổi nơi khám mấy lần; muốn đổi nơi khám', ''),
    'chuyển tuyến': ('tuyến dưới không chữa được; giấy chuyển; chuyển sang bệnh viện khác; được chuyển lên', ''),
    'thủ tục khám bệnh': ('quên mang thẻ; không mang thẻ; quên đem thẻ; dùng căn cước; mang theo gì; đi khám cần mang', ''),
    'hợp đồng khám chữa bệnh': ('ngừng hợp đồng; chấm dứt hợp đồng; bệnh viện có ký hợp đồng; ký hợp đồng bảo hiểm', ''),
    'bệnh viện tư nhân': ('phòng khám tư nhân; bệnh viện quốc tế; bệnh viện ngoài công lập', ''),
    'bệnh mạn tính': ('hen suyễn; lấy thuốc ở trạm y tế; cấp thuốc dài ngày', ''),
    'khám lại': ('bác sĩ hẹn; hẹn tái khám', ''),
    # ---- thanh toán, quỹ ----
    'thanh toán chi phí': ('được trả lại tiền; trả lại tiền; hoàn lại tiền', ''),
    'quỹ bảo hiểm y tế': ('quỹ dùng để làm gì; tiền quỹ', ''),
    'quản lý quỹ': ('đem đi đầu tư; đầu tư; ai quản lý quỹ', ''),
    'nguồn hình thành quỹ': ('sinh lời; tiền sinh lời; tài trợ; viện trợ', ''),
    # ---- quyền, nghĩa vụ, vi phạm ----
    'quyền của người tham gia': ('yêu cầu giải thích; được giải thích; có quyền được cấp thẻ; quyền được khám', ''),
    'nghĩa vụ của người tham gia': ('đóng đúng hạn; chấp hành quy định; phải chấp hành', ''),
    'trách nhiệm của người sử dụng lao động': ('công ty có nghĩa vụ; công ty phải đóng; giao thẻ cho nhân viên', ''),
    'khiếu nại, tố cáo': ('gửi đơn; khiếu nại ở đâu; khiếu nại gửi cho ai; không hài lòng', ''),
    'tranh chấp': ('tranh chấp giữa công ty và nhân viên; kiện công ty', ''),
    'thanh tra': ('ai thanh tra', ''),
    'xử lý vi phạm': ('truy cứu trách nhiệm hình sự; đi tù; hình sự; bị phạt như thế nào; phạt bao nhiêu', ''),
    'hành vi bị nghiêm cấm': ('giả mạo thẻ; sai mục đích; báo cáo sai; gây khó khăn; cản trở; lợi dụng chức vụ; sai sự thật', ''),
    'cơ quan bảo hiểm xã hội': ('cơ quan bảo hiểm', ''),
    'giải thích từ ngữ': ('được hiểu là gì; hiểu là gì', ''),
}

TU_KHOA_MOI = [
    ('nghỉ thai sản', 'chế độ thai sản; đang nghỉ đẻ; nghỉ sinh; nghỉ sinh con; nghỉ đẻ', 'cơ quan bảo hiểm xã hội đóng; khám thai', '12.2'),
    ('nghỉ ốm dài ngày', 'nghỉ ốm; ốm dài ngày; bệnh dài ngày; chế độ ốm đau; trợ cấp ốm đau', 'cơ quan bảo hiểm xã hội đóng', '12.2'),
    ('tai nạn lao động', 'bệnh nghề nghiệp; tai nạn khi làm việc; trợ cấp tai nạn lao động', 'cơ quan bảo hiểm xã hội đóng', '12.2; 13.2'),
    ('nghỉ không lương', 'nghỉ không hưởng lương; tạm hoãn hợp đồng; tạm hoãn hợp đồng lao động', 'nhóm tự đóng', '12.5'),
    ('cơ sở từ thiện, tôn giáo', 'chùa; nhà thờ; cơ sở từ thiện; tu sĩ; nhà sư; trại trẻ mồ côi; cơ sở tôn giáo', 'nhóm tự đóng', '12.5'),
    ('dân quân thường trực', 'dân quân; dân quân tự vệ', 'ngân sách nhà nước đóng', '12.3'),
    ('đại biểu dân cử', 'đại biểu quốc hội; đại biểu hội đồng nhân dân; đại biểu hđnd', 'ngân sách nhà nước đóng', '12.3'),
    ('nghệ nhân', 'nghệ nhân nhân dân; nghệ nhân ưu tú', 'ngân sách nhà nước hỗ trợ mức đóng', '12.4'),
    ('nhân viên y tế thôn bản', 'y tế thôn bản; cô đỡ thôn bản; y tế thôn', 'ngân sách nhà nước hỗ trợ mức đóng', '12.4'),
    ('nạn nhân mua bán người', 'bị mua bán người; nạn nhân buôn người; bị buôn bán', 'ngân sách nhà nước hỗ trợ mức đóng', '12.4'),
    ('hộ nông lâm ngư nghiệp', 'làm nông nghiệp; làm ruộng; nông dân; ngư dân; diêm dân; hộ nông nghiệp; mức sống trung bình; làm nông; trồng lúa; đánh cá', 'ngân sách nhà nước hỗ trợ mức đóng', '12.4'),
    ('người quản lý doanh nghiệp', 'giám đốc; quản lý doanh nghiệp; chủ hộ kinh doanh; hộ kinh doanh; kiểm soát viên; thành viên hội đồng quản trị', 'người lao động', '12.1; 13.1'),
    ('thời gian chờ thẻ', 'trong lúc chờ; thời gian chờ; đang chờ cấp lại; đang chờ đổi thẻ; chờ thẻ mới', 'cấp lại thẻ; đổi thẻ', '18.3; 19.3'),
    ('mẫu thẻ', 'ban hành mẫu thẻ; mẫu thẻ bảo hiểm y tế', 'thẻ bảo hiểm y tế', '16.5'),
    ('máu, chế phẩm máu', 'truyền máu; máu; chế phẩm máu; khí y tế', 'phạm vi được hưởng', '21.1'),
    ('phục hồi chức năng', 'vật lý trị liệu; tập phục hồi; phục hồi sau tai biến', 'phạm vi được hưởng', '21.1'),
    ('danh mục thuốc', 'thuốc ngoài danh mục; ngoài danh mục; thuốc bảo hiểm; danh mục bảo hiểm; thuốc được bảo hiểm', 'thuốc; phạm vi được hưởng', '21.2'),
    ('hết thuốc', 'không có sẵn thuốc; điều chuyển thuốc; ra ngoài mua thuốc; ra ngoài mua; bệnh viện không có thuốc; tự mua thuốc', 'thuốc; thanh toán chi phí', '31.3'),
    ('thanh toán trực tiếp', 'được trả lại tiền; lấy lại tiền đã trả; quên mang thẻ; quên đem thẻ; không mang thẻ; nơi không có hợp đồng; không ký hợp đồng; chỗ không ký hợp đồng', 'thanh toán chi phí; thủ tục khám bệnh', '31.2'),
    ('phương thức thanh toán', 'định suất; giá dịch vụ; nhóm chẩn đoán; thanh toán theo cách nào; thanh toán cho bệnh viện; thanh toán tiền khám cho bệnh viện; trả tiền cho bệnh viện', 'thanh toán chi phí', '30.1'),
    ('bảng kê chi phí', 'bảng kê; xem chi phí; hóa đơn khám; chi tiết chi phí', 'trách nhiệm của cơ sở khám bệnh', '43.7; 43.8'),
    ('trách nhiệm của cơ sở khám bệnh', 'bệnh viện có trách nhiệm; trách nhiệm của bệnh viện; bệnh viện phải làm gì', 'cơ sở khám bệnh, chữa bệnh', '43'),
    ('quyền của cơ sở khám bệnh', 'bệnh viện có quyền; quyền của bệnh viện', 'cơ sở khám bệnh, chữa bệnh', '42'),
    ('quyền của cơ quan bảo hiểm xã hội', 'bảo hiểm xã hội có quyền; bhxh có quyền; quyền của bảo hiểm xã hội', 'cơ quan bảo hiểm xã hội', '40'),
    ('công đoàn', 'tổ chức đại diện người lao động; tổ chức công đoàn; đại diện người sử dụng lao động', 'người lao động', '44; 45'),
    ('bộ tài chính', 'trách nhiệm của bộ tài chính', 'cơ quan quản lý nhà nước', '7'),
    ('bộ lao động', 'bộ lao động thương binh và xã hội; bộ lao động thương binh xã hội', 'cơ quan quản lý nhà nước', '7a'),
    ('bộ giáo dục', 'bộ giáo dục và đào tạo; ngành giáo dục', 'cơ sở giáo dục', '7b'),
    ('bộ quốc phòng, bộ công an', 'bộ quốc phòng; bộ công an', 'quân đội, công an', '7c'),
    ('hoàn trả chi phí do nợ bảo hiểm', 'phải tự trả tiền viện; tự trả tiền viện; đòi lại tiền; hoàn trả chi phí; công ty nợ bảo hiểm; chưa có thẻ do công ty', 'chậm đóng; trốn đóng', '49.4'),
    ('tiền lãi chậm đóng', '0,03%; 0.03%; lãi chậm đóng; phạt chậm đóng; tiền phạt chậm đóng; nộp thêm tiền', 'chậm đóng; xử lý vi phạm', '49.2; 49.3'),
    ('gói dịch vụ y tế cơ bản', 'dịch vụ y tế cơ bản; gói dịch vụ; dịch vụ thiết yếu', 'phạm vi được hưởng', '2.8'),
    ('bảo hiểm y tế là gì', 'bảo hiểm y tế là gì; bhyt là gì; lợi nhuận; kiếm lời; không vì lợi nhuận', 'nguyên tắc bảo hiểm y tế', '2.1'),
    ('phạm vi điều chỉnh', 'áp dụng cho ai; áp dụng cho những ai; đối tượng áp dụng; luật quy định những gì', 'giải thích từ ngữ', '1'),
    ('giao thẻ', 'giao thẻ cho người lao động; giao thẻ cho nhân viên; phát thẻ; công ty giữ thẻ; khi nào nhận thẻ; trả thẻ cho nhân viên', 'cấp thẻ; người sử dụng lao động', '39.3'),
    ('khám theo yêu cầu', 'khám dịch vụ; dịch vụ theo yêu cầu; khám vip; khám chất lượng cao; chọn bác sĩ', 'mức hưởng', '22.6'),
    ('mức hỗ trợ đóng', 'ai quy định mức đóng; chính phủ quy định mức đóng; mức hỗ trợ', 'mức đóng', '13.7'),
    ('ngân sách chuyển tiền đóng', 'ngân sách nhà nước chuyển tiền; chuyển tiền vào quỹ; hằng quý', 'ngân sách nhà nước đóng', '15.4; 15.5'),
    # ---- từ khóa LOẠI CÂU HỎI: kết hợp với từ khóa chủ đề để chọn đúng Khoản trong một Điều ----
    ('hỏi thời hạn', 'bao lâu; mấy ngày; trong bao lâu; sau bao lâu; bao nhiêu ngày; trong thời hạn; thời hạn; ngày làm việc; mất mấy ngày; chậm nhất', '', ''),
    ('hỏi hồ sơ', 'hồ sơ; gồm những gì; giấy tờ gì; cần những gì; cần giấy tờ gì; đơn đề nghị; tờ khai; làm đơn', '', ''),
    ('hỏi định nghĩa', 'là gì; gọi là gì; thế nào là; nghĩa là gì; được hiểu là; là hành vi', 'giải thích từ ngữ', '2; 48a.0; 48b.1'),
]

# ---- Vòng 3 (16/12/2026): cách nói THẬT của người dân, rút từ NỬA A của cong_cu/cau_hoi_thuc_te.py ----
# (câu hỏi trên Cổng BHXH Việt Nam, giao lưu trực tuyến; nửa B được cất đi làm tập test lần 3)
_CACH_NOI_THUC_TE = {
    'tham gia liên tục': ('gia hạn thẻ; gia hạn bhyt; mua tiếp; đóng tiếp; nộp tiền gia hạn; cộng dồn; cộng dồn thời gian; '
                          'tính lại từ đầu; bị tính lại; không bị gián đoạn; mất cả quá trình; đủ 5 năm; trên 5 năm; mốc 5 năm', ''),
    'khám trái tuyến': ('thông tuyến; cùng tuyến; khác nơi đăng ký; khác nơi đăng ký ban đầu; về quê khám; '
                        'đi thẳng lên tuyến trên; không qua tuyến huyện; bị từ chối khám', ''),
    'chuyển tuyến': ('xin giấy chuyển; giấy chuyển tuyến; cho chuyển tuyến; chuyển lên bệnh viện lớn; '
                     'không cho chuyển; giấy giới thiệu; chuyển tuyến 1 lần', ''),
    'cùng chi trả': ('đồng chi trả; không đồng chi trả; miễn cùng chi trả; 6 tháng lương cơ sở; '
                     'lấy lại tiền cùng chi trả; vẫn phải trả 20; trả 20 phần trăm', ''),
    'mức hưởng': ('mức 95%; hưởng 95%; được chi trả 100%; hưởng 100%; chỉ còn 80%; mức hưởng cao hơn; '
                  'chế độ hưởng; hưởng như thế nào; hưởng mức bao nhiêu', ''),
    'phạm vi được hưởng': ('nhổ răng; nhổ răng khôn; trám răng; nội soi; mổ đục thủy tinh thể; phẫu thuật tim; '
                           'mổ u; dụng cụ mổ; vật tư; chi trả phần nào; có được thanh toán không', ''),
    'hộ gia đình': ('chuyển khẩu; tách khẩu; cắt khẩu; không có hộ khẩu; chưa nhập hộ khẩu; ở cùng', ''),
    'quân đội, công an': ('thân nhân quân nhân; thân nhân quân đội; thân nhân công an; quân nhân về hưu', ''),
    'nơi đăng ký khám chữa bệnh ban đầu': ('chọn nơi khám; tự chọn nơi khám; nơi khám ban đầu ghi trên thẻ; '
                                            'đăng ký ở trạm y tế; đăng ký ở bệnh viện', ''),
    'đổi nơi đăng ký khám': ('chuyển nơi khám; chuyển nơi khám chữa bệnh ban đầu; chuyển nơi đăng ký khám', ''),
    'cấp thẻ': ('nhận được thẻ mới; bao lâu nhận được thẻ; báo tăng; báo giảm; thẻ năm mới', ''),
    'giá trị sử dụng của thẻ': ('thẻ chưa dùng được; chưa dùng được; thẻ chưa có giá trị; chờ 30 ngày; bao giờ dùng được', ''),
    'thẻ hết hạn': ('thẻ lại hết hạn; bị cắt thẻ; thẻ bị cắt; không nhìn thấy thời hạn; thời hạn sử dụng thẻ', ''),
    'thuộc nhiều đối tượng': ('đồng thời hưởng; đồng thời thuộc diện; vừa có thẻ; hai thẻ; theo diện nào; đóng theo diện nào', ''),
    'thiết bị y tế thay thế': ('gãy răng; trồng răng giả; răng cửa', ''),
    'bệnh viện tư nhân': ('bệnh viện tư không ký hợp đồng; phòng khám tư nhân', ''),
    'thanh toán chi phí': ('hoàn lại ít tiền; bảo hiểm cá nhân; bảo hiểm thương mại; từ chối thanh toán; '
                           'số tiền phải trả; tiền ra viện', ''),
    'đổi thẻ': ('đổi quyền lợi trên thẻ; điều chỉnh thẻ; nơi khám ghi trên thẻ không đúng', ''),
    'cấp cứu': ('cấp cứu ở bệnh viện khác; không trình thẻ; vào cấp cứu', ''),
}
for _k, (_c, _v) in _CACH_NOI_THUC_TE.items():
    _c0, _v0 = THEM_CACH_NOI.get(_k, ('', ''))
    THEM_CACH_NOI[_k] = ('; '.join(x for x in (_c0, _c) if x), '; '.join(x for x in (_v0, _v) if x))

TU_KHOA_MOI += [
    ('ngoài danh mục bhyt', 'không có trong danh mục; không nằm trong danh mục; thuốc ngoài danh mục bhyt; đổi thuốc khác',
     'danh mục thuốc; thuốc', '21.2'),
    ('chênh lệch viện phí', 'cao hơn số tiền hiển thị; tiền trên app; số tiền hiển thị; bảng kê viện phí',
     'bảng kê chi phí; cùng chi trả', '43.8; 37.5'),
]

# ---- Vòng 4: phân cấp khái niệm (is-a) cho các nhóm "không được hưởng" của Điều 23 ----
# Khái niệm con kế thừa liên kết của khái niệm cha (botox IS-A dịch vụ thẩm mỹ -> Điều 23.6).
# Danh sách con lấy theo hiểu biết y khoa thông thường về từng nhóm mà Điều 23 liệt kê,
# KHÔNG lấy theo câu hỏi bị sai. Lưu ý trung thực: một vài mục (botox, sửa mũi, trai hay gái)
# có xuất hiện trong câu sai của test 2 – vì vậy test 2 không còn dùng để chấm, kết quả chính
# thức lấy từ test 3.
_KHAI_NIEM_CON = {
    'dịch vụ thẩm mỹ': ('tiêm botox; botox; sửa mũi; nhấn mí; cắt mắt hai mí; phun xăm; xăm môi; '
                        'tẩy nốt ruồi; trị nám; tắm trắng; làm trắng da; nâng mông; gọt hàm', ''),
    'xét nghiệm thai': ('trai hay gái; con trai hay con gái; giới tính thai nhi', ''),
    'tật khúc xạ': ('mổ lác; mổ lé; mắt bị lác', ''),
    'khám sức khỏe định kỳ': ('khám sức khỏe thi bằng lái; khám sức khỏe đi học; khám sức khỏe đi xuất khẩu lao động; '
                              'khám sức khỏe kết hôn', ''),
    'thiết bị y tế thay thế': ('kính áp tròng; răng sứ; niềng răng; bọc răng sứ', ''),
}
for _k, (_c, _v) in _KHAI_NIEM_CON.items():
    _c0, _v0 = THEM_CACH_NOI.get(_k, ('', ''))
    THEM_CACH_NOI[_k] = ('; '.join(x for x in (_c0, _c) if x), '; '.join(x for x in (_v0, _v) if x))

# Bổ sung SAU khi đã chạy test 3 (16/12), theo câu người dùng thử trên web: "lợi ích của đóng bảo hiểm y tế"
# không khớp từ khóa nào nên bị kéo sang Điều 44. Thêm cách nói "lợi ích" cho quyền của người tham gia.
# Thay đổi này KHÔNG làm đổi kết quả test 3 đã báo cáo (test 3 chỉ chạy 1 lần, trước khi sửa).
_SAU_TEST_3 = {
    'quyền của người tham gia': ('lợi ích của bảo hiểm y tế; lợi ích khi tham gia; lợi ích của đóng bảo hiểm y tế; '
                                 'lợi ích của việc đóng; lợi ích; có lợi gì; có lợi ích gì; được lợi gì; được gì khi tham gia; '
                                 'được hưởng những gì', ''),
}
for _k, (_c, _v) in _SAU_TEST_3.items():
    _c0, _v0 = THEM_CACH_NOI.get(_k, ('', ''))
    THEM_CACH_NOI[_k] = ('; '.join(x for x in (_c0, _c) if x), '; '.join(x for x in (_v0, _v) if x))

# (A) Mở rộng có hệ thống SAU test 3 (16/12): rà từng Điều trong 57 Điều, Điều nào chỉ có 1–2 từ khóa / ít cách nói
# thì thêm cách hỏi đời thường bám đúng nội dung Khoản (đọc từ văn bản Luật). Chỉ thêm cụm ≥ 2 chữ để tránh khớp nhầm.
# Thay đổi này không làm đổi kết quả test 3 đã báo cáo; cần bộ test mới (test 4) để đo.
_MO_RONG_THEO_DIEU = {
    # Điều 1–8: phạm vi, nguyên tắc, chính sách, quản lý nhà nước, trách nhiệm các Bộ, UBND
    'phạm vi điều chỉnh': ('luật bảo hiểm y tế quy định gì; luật này quy định về; luật quy định về những gì; '
                           'bảo hiểm y tế mang tính kinh doanh; bảo hiểm y tế kinh doanh; áp dụng với người nước ngoài', ''),
    'nguyên tắc bảo hiểm y tế': ('nguyên tắc của bảo hiểm y tế; nguyên tắc hoạt động; dựa trên nguyên tắc nào; san sẻ rủi ro; '
                                 'người khỏe giúp người ốm; tương trợ cộng đồng; chia sẻ rủi ro giữa những người tham gia', ''),
    'chính sách của nhà nước': ('nhà nước có chính sách gì; chính sách bảo hiểm y tế; nhà nước ưu đãi; khuyến khích tham gia; '
                                'nhà nước tạo điều kiện; ưu đãi đầu tư quỹ', ''),
    'cơ quan quản lý nhà nước': ('ai quản lý bảo hiểm y tế; cơ quan nào quản lý bảo hiểm y tế; bộ nào quản lý bảo hiểm y tế; '
                                 'bộ nào phụ trách bảo hiểm y tế; chính phủ thống nhất quản lý', ''),
    'bộ y tế': ('bộ y tế làm gì; bộ y tế có trách nhiệm gì; nhiệm vụ của bộ y tế; bộ y tế ban hành; bộ y tế quy định', ''),
    'bộ tài chính': ('bộ tài chính làm gì; nhiệm vụ của bộ tài chính; bộ tài chính có trách nhiệm gì', ''),
    'bộ lao động': ('bộ lao động làm gì; bộ lao động có trách nhiệm gì; nhiệm vụ của bộ lao động', ''),
    'bộ giáo dục': ('bộ giáo dục làm gì; bộ giáo dục có trách nhiệm gì; nhiệm vụ của bộ giáo dục', ''),
    'bộ quốc phòng, bộ công an': ('bộ quốc phòng làm gì; bộ công an làm gì; trách nhiệm của bộ quốc phòng; '
                                  'trách nhiệm của bộ công an', ''),
    'ủy ban nhân dân': ('ủy ban nhân dân tỉnh; ủy ban nhân dân xã; ủy ban phường; chính quyền xã; ủy ban có trách nhiệm gì; '
                        'xã có trách nhiệm gì; trách nhiệm của ủy ban; xã lập danh sách', ''),
    # Điều 10, 29, 33–35: kiểm toán, giám định, quỹ
    'kiểm toán quỹ': ('kiểm toán nhà nước; ai kiểm toán quỹ; kiểm toán quỹ bảo hiểm y tế; bao lâu kiểm toán; '
                      'ai kiểm tra quỹ; định kỳ ba năm', ''),
    'giám định bảo hiểm y tế': ('nội dung giám định; ai giám định; giám định hồ sơ; thẩm định chi phí; '
                                'giám định chi phí khám chữa bệnh; kết quả giám định', ''),
    'quản lý quỹ': ('quỹ được dùng thế nào; tiền đóng được dùng vào việc gì; tiền bảo hiểm dùng vào đâu; quỹ dự phòng; '
                    'kết dư quỹ; bội chi quỹ; quỹ bị thiếu; vượt quỹ; tiền nhàn rỗi của quỹ; báo cáo quốc hội', ''),
    # Điều 36–45: quyền, trách nhiệm các bên
    'nghĩa vụ của người tham gia': ('người tham gia phải làm gì; tôi phải làm gì khi tham gia; phải đóng đầy đủ; '
                                    'giữ gìn thẻ; không cho người khác mượn thẻ; phải xuất trình thẻ', ''),
    'quyền của cơ quan bảo hiểm xã hội': ('bảo hiểm xã hội được quyền; bhxh từ chối thanh toán; bảo hiểm xã hội từ chối thanh toán; '
                                          'bhxh yêu cầu cung cấp thông tin; bảo hiểm xã hội được kiểm tra', ''),
    'trách nhiệm của cơ quan bảo hiểm xã hội': ('bhxh phải làm gì; nhiệm vụ của bảo hiểm xã hội; bhxh chậm cấp thẻ; '
                                                'bhxh phải thanh toán; bảo hiểm xã hội phải trả lời; bhxh phải giải đáp', ''),
    'quyền của cơ sở khám bệnh': ('bệnh viện được quyền gì; bệnh viện được tạm ứng; quyền của phòng khám; '
                                  'cơ sở y tế có quyền; bệnh viện được thanh toán theo hợp đồng', ''),
    'trách nhiệm của cơ sở khám bệnh': ('phòng khám phải làm gì; bệnh viện từ chối khám bhyt; bệnh viện không nhận thẻ; '
                                        'bệnh viện bắt mua thuốc ngoài; bệnh viện phải công khai; cơ sở y tế có trách nhiệm', ''),
    'công đoàn': ('công đoàn có quyền gì; công đoàn làm gì; công đoàn có trách nhiệm gì; nhờ công đoàn; công đoàn công ty; '
                  'ban chấp hành công đoàn; hiệp hội doanh nghiệp; liên minh hợp tác xã', ''),
    # Điều 46–48, 50, 51: thanh tra, khiếu nại, tranh chấp, chuyển tiếp, hiệu lực
    'thanh tra': ('thanh tra y tế; thanh tra chuyên ngành; cơ quan nào thanh tra; ai thanh tra bảo hiểm y tế', ''),
    'khiếu nại, tố cáo': ('khiếu nại ở đâu; tố cáo ở đâu; gửi đơn khiếu nại; khiếu nại bảo hiểm xã hội; khiếu nại bệnh viện; '
                          'phản ánh sai phạm', ''),
    'tranh chấp': ('giải quyết tranh chấp; khởi kiện; kiện ra tòa; tòa án; hòa giải; tranh chấp với bệnh viện; '
                   'tranh chấp với bảo hiểm xã hội', ''),
    'điều khoản chuyển tiếp': ('thẻ cấp trước khi luật có hiệu lực; thẻ cũ còn dùng được không; '
                               'thẻ khám miễn phí trẻ em cũ; trước khi luật có hiệu lực', ''),
    'hiệu lực thi hành': ('luật có hiệu lực từ ngày nào; luật áp dụng từ khi nào; luật mới áp dụng khi nào; '
                          'bắt đầu áp dụng; luật sửa đổi có hiệu lực', ''),
    # các Điều khác có ít cách nói
    'cơ sở khám bệnh, chữa bệnh': ('bệnh viện nào nhận bhyt; khám bhyt ở đâu; chỗ nào khám được bảo hiểm; '
                                   'bệnh viện nào khám bảo hiểm', ''),
    'hợp đồng khám chữa bệnh': ('bệnh viện có hợp đồng bhyt không; bệnh viện không còn nhận bhyt; thời hạn hợp đồng', ''),
    'mẫu thẻ': ('ai ban hành mẫu thẻ; thẻ in những gì; thông tin trên thẻ', ''),
    'cơ sở giáo dục': ('trường thu tiền bảo hiểm; nhà trường thu bhyt; trường bắt mua bảo hiểm; mua bảo hiểm qua trường; '
                       'đóng qua trường', ''),
    'bảo hiểm y tế toàn dân': ('bao phủ toàn dân; tất cả mọi người đều phải', ''),
    'dân tộc thiểu số': ('người dân tộc thiểu số; vùng sâu vùng xa; xã đảo; huyện đảo; vùng kinh tế xã hội đặc biệt khó khăn', ''),
    'trợ cấp thất nghiệp': ('đang hưởng thất nghiệp; nhận trợ cấp thất nghiệp; hưởng bảo hiểm thất nghiệp', ''),
    'cơ quan bảo hiểm xã hội đóng': ('bảo hiểm xã hội đóng cho; do bhxh đóng', ''),
    'vận chuyển người bệnh': ('xe chuyển viện; chi phí xe cấp cứu; tiền xe chuyển viện; vận chuyển bệnh nhân', ''),
    'phục hồi chức năng': ('tập vật lý trị liệu; phục hồi sau mổ; phục hồi sau đột quỵ', ''),
    'giám định y khoa': ('giám định sức khỏe; khám giám định; giám định khả năng lao động', ''),
    'thử nghiệm lâm sàng': ('thử nghiệm thuốc; tham gia thử nghiệm; nghiên cứu lâm sàng', ''),
    'trẻ em dưới 6 tuổi': ('1 tuổi; 2 tuổi; 3 tuổi; 4 tuổi; 5 tuổi; dưới 6 tuổi; chưa đủ 6 tuổi; con nhỏ; '
                           'bé mấy tháng; con mấy tháng tuổi', ''),
}
for _k, (_c, _v) in _MO_RONG_THEO_DIEU.items():
    _c0, _v0 = THEM_CACH_NOI.get(_k, ('', ''))
    THEM_CACH_NOI[_k] = ('; '.join(x for x in (_c0, _c) if x), '; '.join(x for x in (_v0, _v) if x))

# Từ khóa mới cho Điều chưa có từ khóa nào (Điều 9, 52) và Điều 38 (chỉ dùng chung từ khóa với Điều 39)
TU_KHOA_MOI += [
    ('cơ quan thực hiện bảo hiểm y tế', 'ai thực hiện bảo hiểm y tế; cơ quan nào thực hiện bảo hiểm y tế; ai tổ chức thực hiện; '
     'cơ quan nào phụ trách bhyt; chức năng của bảo hiểm xã hội; chức năng của bhxh; cơ cấu tổ chức của bảo hiểm xã hội',
     'cơ quan bảo hiểm xã hội', '9.1; 9.2'),
    ('quy định chi tiết và hướng dẫn thi hành', 'ai hướng dẫn thi hành; hướng dẫn thi hành luật; văn bản hướng dẫn; '
     'nghị định hướng dẫn; quy định chi tiết luật; chính phủ hướng dẫn', 'hiệu lực thi hành', '52.0'),
    ('quyền của người đóng bảo hiểm', 'công ty có quyền gì; quyền của công ty đóng bảo hiểm; người đóng bảo hiểm có quyền gì; '
     'quyền của tổ chức đóng; quyền của doanh nghiệp; đơn vị đóng có quyền; công ty đóng bảo hiểm có quyền; '
     'công ty đóng bhyt có quyền; doanh nghiệp đóng bảo hiểm có quyền; người sử dụng lao động có quyền', 'trách nhiệm của người sử dụng lao động', '38.1; 38.2'),
]
