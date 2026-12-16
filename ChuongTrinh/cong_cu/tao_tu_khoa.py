"""Tạo file du_lieu/tu_khoa.xlsx lần đầu (bản khởi tạo của từ điển từ khóa).

Sau khi tạo, nhóm SỬA TRỰC TIẾP TRÊN EXCEL, không cần chạy lại file này.
Chạy lại sẽ GHI ĐÈ file Excel.

Mỗi từ khóa gồm:
  tu_khoa        tên chuẩn của từ khóa (một đỉnh trong mạng ngữ nghĩa)
  cach_noi_khac  từ đồng nghĩa, cách nói thường ngày, viết tắt (cách nhau bằng dấu ;)
  lien_quan_toi  các từ khóa có liên quan (các cung của mạng ngữ nghĩa)
  nam_o_dieu     các Khoản chứa từ khóa, dạng Điều.Khoản, ví dụ 12.4 (= Điều 12 Khoản 4)
                 = vị trí dò tự động trong văn bản luật + vị trí gán tay

Cách chạy:  python cong_cu/tao_tu_khoa.py
"""
import sys
from pathlib import Path

from openpyxl import Workbook, load_workbook

GOC = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(GOC))
from tra_cuu.xu_ly_cau import tach_tu, _tim_cum  # noqa: E402

# (tu_khoa, cach_noi_khac, lien_quan_toi, vị trí gán tay: "13" = cả Điều 13, "13.6" = Khoản 6 Điều 13)
TU_KHOA = [
    # ---------- Đối tượng tham gia ----------
    ('đối tượng tham gia', 'ai phải tham gia; ai phải mua; ai được tham gia; bắt buộc tham gia; bắt buộc mua; có phải mua; có phải tham gia; có bắt buộc; phải tham gia; phải mua', 'mức đóng; thẻ bảo hiểm y tế; bảo hiểm y tế toàn dân', '12.1; 12.2; 12.3; 12.4; 12.5'),
    ('học sinh, sinh viên', 'sinh viên; học sinh; hssv; người đi học; học đại học; đang đi học; học cao đẳng; học phổ thông', 'đối tượng tham gia; ngân sách nhà nước hỗ trợ mức đóng; cơ sở giáo dục', '12.4; 17.1; 13.3'),
    ('trẻ em dưới 6 tuổi', 'trẻ em; trẻ dưới 6 tuổi; con nhỏ; em bé; trẻ nhỏ; bé dưới 6 tuổi; 72 tháng tuổi; con dưới 6 tuổi', 'ngân sách nhà nước đóng; thủ tục khám bệnh', '12.3; 16.3; 28.1; 13.3; 22.1'),
    ('hộ nghèo', 'hộ gia đình nghèo; người nghèo; gia đình nghèo', 'ngân sách nhà nước đóng', '12.3; 22.1'),
    ('hộ cận nghèo', 'cận nghèo; hộ gia đình cận nghèo', 'ngân sách nhà nước hỗ trợ mức đóng', '12.4; 13.3; 22.1'),
    ('người lao động', 'công nhân; nhân viên; người đi làm; làm công ăn lương; hợp đồng lao động; đi làm công ty', 'người sử dụng lao động; tiền lương làm căn cứ đóng; mức đóng', '12.1; 13.1'),
    ('người sử dụng lao động', 'công ty; doanh nghiệp; chủ doanh nghiệp; chủ lao động; nơi làm việc', 'người lao động; chậm đóng; trốn đóng; trách nhiệm của người sử dụng lao động', '13.1; 15.1'),
    ('cán bộ, công chức, viên chức', 'công chức; viên chức; cán bộ', 'người lao động', '12.1; 13.1'),
    ('người hưởng lương hưu', 'lương hưu; về hưu; nghỉ hưu; hưu trí; người về hưu', 'cơ quan bảo hiểm xã hội đóng', '12.2; 13.2; 22.1'),
    ('trợ cấp thất nghiệp', 'thất nghiệp; mất việc; bị mất việc; nghỉ việc', 'cơ quan bảo hiểm xã hội đóng', '12.2; 13.2'),
    ('người có công với cách mạng', 'người có công; cựu chiến binh; thương binh; liệt sĩ; thân nhân liệt sĩ', 'ngân sách nhà nước đóng', '12.3; 22.1'),
    ('hộ gia đình', 'theo hộ gia đình; mua theo hộ; cả nhà; cả gia đình; mua cho cả nhà; mua cho gia đình; hình thức hộ gia đình', 'giảm trừ mức đóng; nhóm tự đóng', '12.5; 13.4; 13.6; 15.6'),
    ('nhóm tự đóng', 'tự đóng; tự mua; tự nguyện; mua tự nguyện; tự bỏ tiền mua', 'hộ gia đình; mức tham chiếu', '12.5; 13.4'),
    ('người nước ngoài', 'nước ngoài; người ngoại quốc; công dân nước ngoài; du học sinh; lưu học sinh; học bổng; có học bổng', 'đối tượng tham gia', '12.1; 12.3'),
    ('dân tộc thiểu số', 'người dân tộc; đồng bào dân tộc; vùng khó khăn; vùng đặc biệt khó khăn', 'hộ cận nghèo; khám trái tuyến', '12.3; 12.4; 22.4'),
    ('người cao tuổi', 'người già; trên 75 tuổi; đủ 75 tuổi; 75 tuổi; 70 tuổi; trợ cấp hưu trí xã hội; ông bà già', 'ngân sách nhà nước đóng', '12.3'),
    ('quân đội, công an', 'bộ đội; quân nhân; sĩ quan; công an; chiến sĩ; nghĩa vụ quân sự; đi nghĩa vụ; tại ngũ; đang tại ngũ', 'ngân sách nhà nước đóng', '12.3; 22.1; 13.3'),
    ('người hiến bộ phận cơ thể', 'hiến tạng; hiến nội tạng; hiến bộ phận cơ thể; hiến thận; hiến gan', 'ngân sách nhà nước đóng; thủ tục khám bệnh', '12.3; 28.1'),
    ('thuộc nhiều đối tượng', 'nhiều đối tượng; đồng thời thuộc; thuộc 2 đối tượng; thuộc hai đối tượng; vừa là sinh viên vừa', 'thứ tự đóng; mức hưởng', '13.5; 22.2'),
    ('bảo hiểm y tế toàn dân', 'toàn dân; mọi người phải tham gia; ai cũng phải tham gia', 'đối tượng tham gia', ''),
    # ---------- Mức đóng, phương thức đóng ----------
    ('mức đóng', 'đóng bao nhiêu; phải đóng bao nhiêu; giá mua bảo hiểm; giá thẻ bảo hiểm; bao nhiêu tiền; tiền đóng; phí bảo hiểm; mức phí; mua bao nhiêu tiền; hết bao nhiêu tiền; tốn bao nhiêu; đóng bảo hiểm y tế bao nhiêu; đóng bhyt bao nhiêu; đóng theo mức nào; đóng bao nhiêu tiền; đóng bảo hiểm y tế bao nhiêu tiền', 'mức tham chiếu; tiền lương làm căn cứ đóng; phương thức đóng; ngân sách nhà nước hỗ trợ mức đóng', '13'),
    ('mức tham chiếu', 'lương cơ sở; mức lương cơ sở; lương tối thiểu', 'mức đóng', ''),
    ('tiền lương làm căn cứ đóng', 'tiền lương; lương tháng; tiền công; căn cứ đóng; tính theo lương', 'mức đóng; người lao động', '14'),
    ('ngân sách nhà nước đóng', 'nhà nước đóng; nhà nước trả tiền; được cấp miễn phí; miễn phí; không phải đóng; được tặng thẻ; được cấp thẻ miễn phí', 'trẻ em dưới 6 tuổi; hộ nghèo; người có công với cách mạng', '12.3; 13.3'),
    ('ngân sách nhà nước hỗ trợ mức đóng', 'nhà nước hỗ trợ; được hỗ trợ; hỗ trợ tiền đóng; hỗ trợ một phần; được giảm tiền đóng', 'học sinh, sinh viên; hộ cận nghèo', '12.4; 13.3'),
    ('cơ quan bảo hiểm xã hội đóng', 'bhxh đóng; bảo hiểm xã hội đóng', 'người hưởng lương hưu; trợ cấp thất nghiệp', '12.2; 13.2'),
    ('giảm trừ mức đóng', 'giảm trừ; người thứ hai; người thứ ba; người thứ tư; người thứ năm; giảm giá; được giảm; mua nhiều người; giảm cho thành viên', 'hộ gia đình', '13.6'),
    ('thứ tự đóng', 'đóng theo đối tượng nào; ưu tiên đóng', 'thuộc nhiều đối tượng', '13.5'),
    ('phương thức đóng', 'cách đóng; đóng hằng tháng; đóng theo quý; đóng 3 tháng; đóng 6 tháng; đóng 12 tháng; đóng một năm; đóng định kỳ; đóng ở đâu; đóng như thế nào; bao lâu một lần; mấy tháng một lần', 'mức đóng; thời hạn đóng', '15'),
    ('thời hạn đóng', 'hạn đóng; hạn chót đóng; chậm nhất; khi nào phải đóng; hạn nộp tiền; hạn chót; hằng tháng là khi nào', 'chậm đóng; phương thức đóng', '15.8'),
    ('chậm đóng', 'đóng trễ; nợ bảo hiểm; nợ tiền bảo hiểm; chưa đóng; công ty chưa đóng; nộp trễ', 'trốn đóng; người sử dụng lao động; thời hạn đóng', '48a; 11.1'),
    ('trốn đóng', 'không đóng; né đóng; trốn bảo hiểm; công ty không đóng; khai lương thấp; không đóng cho nhân viên', 'chậm đóng; xử lý vi phạm', '48b; 11.1'),
    # ---------- Thẻ bảo hiểm y tế ----------
    ('thẻ bảo hiểm y tế', 'thẻ bhyt; thẻ bảo hiểm; thẻ y tế; thẻ', 'mã số bảo hiểm y tế; giá trị sử dụng của thẻ; cấp thẻ', '16'),
    ('mã số bảo hiểm y tế', 'mã số; mã bhyt; mã thẻ; số thẻ; mã bảo hiểm', 'thẻ bảo hiểm y tế', '16.1; 16.2'),
    ('thẻ điện tử', 'thẻ bản điện tử; thẻ trên điện thoại; vneid; vssid; ứng dụng vssid; căn cước; căn cước công dân; cccd; thẻ giấy; bản giấy; điện thoại', 'thẻ bảo hiểm y tế; thủ tục khám bệnh', '16.1; 17.3; 28.1'),
    ('giá trị sử dụng của thẻ', 'thẻ có giá trị; khi nào dùng được thẻ; thẻ có hiệu lực; hiệu lực của thẻ; bao lâu thì dùng được; khi nào được dùng; khi nào có hiệu lực; sau 30 ngày; mới mua; vừa mua', 'thẻ hết hạn; tham gia liên tục', '16.3'),
    ('thẻ hết hạn', 'hết hạn; hết hạn sử dụng; thẻ hết hiệu lực; thẻ không có giá trị; thẻ bị tẩy xóa; thẻ không dùng được; thẻ bị sửa; tẩy xóa; bị tẩy xóa; còn giá trị không', 'giá trị sử dụng của thẻ; tham gia liên tục', '16.4'),
    ('tham gia liên tục', 'liên tục; đóng liên tục; gián đoạn; bị ngắt quãng; không liên tục; đứt quãng; 5 năm liên tục; quên gia hạn; gia hạn', 'giá trị sử dụng của thẻ; mức hưởng', '16.3; 22.1'),
    ('cấp thẻ', 'làm thẻ; đăng ký làm thẻ; hồ sơ cấp thẻ; tờ khai; mua thẻ ở đâu; làm thẻ ở đâu; danh sách tham gia; mua bảo hiểm y tế ở đâu; được cấp thẻ', 'thẻ bảo hiểm y tế; cơ quan bảo hiểm xã hội', '17'),
    ('cấp lại thẻ', 'mất thẻ; làm mất thẻ; thất lạc thẻ; bị mất thẻ; làm lại thẻ; đánh mất thẻ', 'đổi thẻ; thẻ bảo hiểm y tế', '18'),
    ('đổi thẻ', 'thẻ rách; thẻ hỏng; thẻ nát; sai thông tin trên thẻ; sai tên; thẻ ghi sai; sửa thông tin thẻ; thẻ bị rách; được đổi; đổi lại thẻ; bị rách; rách; hỏng; bị hỏng; ghi sai; bị ghi sai; thông tin sai; sai ngày sinh', 'cấp lại thẻ; phí đổi thẻ', '19'),
    ('phí đổi thẻ', 'đổi thẻ mất phí; đổi thẻ có mất tiền; lệ phí đổi thẻ; đổi thẻ tốn tiền', 'đổi thẻ', '19.4'),
    ('thu hồi thẻ', 'bị thu hồi thẻ; tịch thu thẻ; cấp trùng thẻ; gian lận thẻ; bị thu hồi; thu hồi', 'tạm giữ thẻ; hành vi bị nghiêm cấm', '20.1'),
    ('tạm giữ thẻ', 'dùng thẻ của người khác; mượn thẻ; cho mượn thẻ; dùng thẻ người khác; mượn thẻ của bạn; thẻ của người khác; của người khác đi khám; thẻ người khác', 'thu hồi thẻ; nghĩa vụ của người tham gia', '20.2; 37.2'),
    # ---------- Quyền lợi, mức hưởng ----------
    ('phạm vi được hưởng', 'được chi trả những gì; bảo hiểm trả những gì; quyền lợi; được thanh toán những gì; chi trả gì; được hưởng gì; bảo hiểm có trả; có được bảo hiểm trả; chi phí nào; những chi phí nào; trả cho những khoản nào; những khoản nào', 'mức hưởng; không được hưởng', '21'),
    ('khám thai', 'khám thai định kỳ; sinh con; sinh đẻ; mang thai; thai sản; đi đẻ; sinh em bé', 'phạm vi được hưởng; xét nghiệm thai', '21.1'),
    ('khám chữa bệnh từ xa', 'khám bệnh từ xa; chữa bệnh từ xa; khám từ xa; khám online; khám qua mạng; khám tại nhà; bác sĩ gia đình; y học gia đình', 'phạm vi được hưởng', '21.1'),
    ('vận chuyển người bệnh', 'xe cấp cứu; tiền xe; chi phí vận chuyển; chở người bệnh', 'chuyển tuyến; phạm vi được hưởng', '21.1'),
    ('thuốc', 'tiền thuốc; mua thuốc; danh mục thuốc; thiết bị y tế; vật tư y tế; xét nghiệm; dịch vụ kỹ thuật', 'phạm vi được hưởng', '21.1; 21.2'),
    ('mức hưởng', 'được hưởng bao nhiêu; được trả bao nhiêu; bao nhiêu phần trăm; bao nhiêu %; được chi trả bao nhiêu; tỷ lệ hưởng; được giảm bao nhiêu; được thanh toán bao nhiêu; được bao nhiêu; hưởng bao nhiêu; chi trả bao nhiêu; trả bao nhiêu; trả mấy phần trăm; mấy phần trăm; một lần khám; chi phí thấp', 'phạm vi được hưởng; khám đúng tuyến; khám trái tuyến; cùng chi trả', '22'),
    ('cùng chi trả', 'đồng chi trả; tự trả; phải trả thêm; tự bỏ tiền; phần còn lại; tiền phải tự trả; trả thêm bao nhiêu; phần chi phí; ai thanh toán phần còn lại; không trả thì ai', 'mức hưởng; tham gia liên tục', '22.1; 37.5'),
    ('khám trái tuyến', 'trái tuyến; vượt tuyến; khám không đúng nơi đăng ký; khám sai tuyến; tự đi khám; không có giấy chuyển viện; không đúng tuyến; khám nơi khác; không đúng nơi đăng ký', 'mức hưởng; nơi đăng ký khám chữa bệnh ban đầu; chuyển tuyến', '22.4'),
    ('khám đúng tuyến', 'đúng tuyến; đúng nơi đăng ký; khám đúng nơi; có giấy chuyển viện', 'mức hưởng; nơi đăng ký khám chữa bệnh ban đầu', '22.1'),
    ('cấp cứu', 'trường hợp khẩn cấp; tai nạn; nguy kịch; đi cấp cứu', 'mức hưởng; vận chuyển người bệnh', '22.5'),
    ('khám sức khỏe định kỳ', 'khám sức khỏe; khám tổng quát; khám sàng lọc; khám định kỳ; khám sức khỏe đi làm; khám sức khỏe xin việc', 'không được hưởng; mức hưởng', '22.5a; 23.3; 21.3'),
    ('nội trú', 'điều trị nội trú; nằm viện; nhập viện; nằm điều trị; phải nằm viện', 'ngoại trú; mức hưởng; khám trái tuyến', ''),
    ('ngoại trú', 'khám ngoại trú; không nằm viện; khám rồi về', 'nội trú; mức hưởng', ''),
    ('cấp chuyên sâu', 'bệnh viện tuyến tỉnh; bệnh viện tuyến trung ương; tuyến tỉnh; tuyến trung ương; bệnh viện lớn; bệnh viện trung ương; bệnh viện tỉnh', 'khám trái tuyến; cấp cơ bản', ''),
    ('cấp cơ bản', 'bệnh viện tuyến huyện; tuyến huyện; bệnh viện huyện; trung tâm y tế huyện', 'cấp chuyên sâu; cấp ban đầu; khám trái tuyến', ''),
    ('cấp ban đầu', 'trạm y tế; trạm y tế xã; trạm y tế phường; tuyến xã; phòng khám đa khoa khu vực', 'nơi đăng ký khám chữa bệnh ban đầu; mức hưởng', '22.1; 22.4'),
    ('bệnh hiếm, bệnh hiểm nghèo', 'bệnh hiếm; bệnh hiểm nghèo; ung thư; bệnh nặng; phẫu thuật; kỹ thuật cao; bệnh hiểm', 'khám trái tuyến; mức hưởng', '22.4'),
    ('thay đổi nơi tạm trú', 'tạm trú; chuyển nơi ở; đi làm xa; ở xa; lưu trú; đi công tác; học xa nhà; đi học xa', 'khám trái tuyến; nơi đăng ký khám chữa bệnh ban đầu', '22.3'),
    ('không được hưởng', 'không được chi trả; bảo hiểm không trả; không được thanh toán; không được bảo hiểm; không được hưởng bảo hiểm; loại trừ; có được hưởng không; có được chi trả không', 'phạm vi được hưởng', '23'),
    ('dịch vụ thẩm mỹ', 'thẩm mỹ; phẫu thuật thẩm mỹ; làm đẹp; nâng mũi; cắt mí; spa', 'không được hưởng', '23.6'),
    ('tật khúc xạ', 'cận thị; viễn thị; loạn thị; mổ cận; mổ mắt cận; lác mắt; mắt lác; điều trị lác; bị cận', 'không được hưởng', '23.7'),
    ('thiết bị y tế thay thế', 'kính mắt; răng giả; chân giả; tay giả; máy trợ thính; mắt giả; làm răng giả; trồng răng; kính cận; cắt kính', 'không được hưởng', '23.8'),
    ('nghiện ma túy', 'cai nghiện; nghiện rượu; ma túy; cai rượu; chất gây nghiện', 'không được hưởng', '23.11'),
    ('hỗ trợ sinh sản', 'thụ tinh ống nghiệm; làm ivf; ivf; phá thai; nạo hút thai; kế hoạch hóa gia đình; đặt vòng; bỏ thai', 'không được hưởng; khám thai', '23.5'),
    ('điều dưỡng, an dưỡng', 'an dưỡng; điều dưỡng; nghỉ dưỡng', 'không được hưởng', '23.2'),
    ('thảm họa', 'thiên tai; thảm hoạ', 'không được hưởng', '23.9'),
    ('giám định y khoa', 'giám định pháp y; giám định thương tật; giám định tâm thần', 'không được hưởng', '23.13'),
    ('thử nghiệm lâm sàng', 'nghiên cứu khoa học; thử thuốc mới', 'không được hưởng', '23.14'),
    ('xét nghiệm thai', 'chẩn đoán thai; siêu âm giới tính; xác định giới tính thai nhi; xét nghiệm giới tính; xem giới tính', 'không được hưởng; khám thai', '23.4'),
    # ---------- Khám bệnh, chữa bệnh ----------
    ('nơi đăng ký khám chữa bệnh ban đầu', 'nơi đăng ký ban đầu; nơi đăng ký khám; nơi khám ban đầu; đăng ký khám ban đầu; bệnh viện đăng ký; nơi khám bệnh ban đầu; kcb ban đầu; đăng ký khám chữa bệnh ban đầu; đăng ký khám bệnh ban đầu; khám bệnh ban đầu; chỗ khám ban đầu', 'đổi nơi đăng ký khám; khám đúng tuyến; khám trái tuyến', '26'),
    ('đổi nơi đăng ký khám', 'đổi nơi khám; thay đổi nơi đăng ký; chuyển nơi đăng ký; đổi bệnh viện; đổi nơi khám ban đầu; thay đổi nơi khám; đổi nơi đăng ký', 'nơi đăng ký khám chữa bệnh ban đầu; đổi thẻ', '26.1; 19.1'),
    ('chuyển tuyến', 'chuyển viện; giấy chuyển viện; giấy chuyển tuyến; chuyển bệnh viện; chuyển người bệnh; xin chuyển viện; chuyển lên tuyến trên; chuyển lên trên; chuyển viện giữa', 'khám trái tuyến; khám đúng tuyến', '27; 28.3'),
    ('thủ tục khám bệnh', 'thủ tục; cần mang gì; mang giấy tờ gì; xuất trình; giấy tờ khi đi khám; đi khám cần gì; hồ sơ khám; cần giấy tờ gì; mang theo giấy tờ; giấy tờ gì; mang theo', 'thẻ bảo hiểm y tế; thẻ điện tử; giấy tờ tùy thân', '28'),
    ('giấy tờ tùy thân', 'chứng minh nhân dân; giấy tờ chứng minh nhân thân; cmnd; giấy khai sinh; giấy tờ tùy thân có ảnh', 'thủ tục khám bệnh', '28.1'),
    ('khám lại', 'tái khám; hẹn khám lại', 'thủ tục khám bệnh', '28.2'),
    ('cơ sở khám bệnh, chữa bệnh', 'bệnh viện; phòng khám; cơ sở y tế; nơi khám bệnh', 'hợp đồng khám chữa bệnh; nơi đăng ký khám chữa bệnh ban đầu', '24'),
    ('bệnh viện tư nhân', 'bệnh viện tư; phòng khám tư; tư nhân; ngoài công lập', 'cơ sở khám bệnh, chữa bệnh; hợp đồng khám chữa bệnh', '24'),
    ('hợp đồng khám chữa bệnh', 'hợp đồng khám bệnh; hợp đồng với bệnh viện; ký hợp đồng', 'cơ sở khám bệnh, chữa bệnh', '25'),
    ('giám định bảo hiểm y tế', 'giám định bhyt; giám định viên', 'thanh toán chi phí', '29'),
    ('bệnh mạn tính', 'bệnh mãn tính; tiểu đường; cao huyết áp; huyết áp cao; bệnh lâu năm; lấy thuốc hằng tháng; đái tháo đường', 'chuyển tuyến; thuốc', '27.2'),
    # ---------- Thanh toán, quỹ ----------
    ('thanh toán chi phí', 'thanh toán; hoàn tiền; lấy lại tiền; được hoàn tiền; thanh toán trực tiếp; đòi lại tiền; hoàn trả', 'mức hưởng; giám định bảo hiểm y tế', '30; 31; 32'),
    ('quỹ bảo hiểm y tế', 'quỹ bhyt; quỹ', 'nguồn hình thành quỹ; quản lý quỹ', '33; 34; 35'),
    ('nguồn hình thành quỹ', 'quỹ lấy tiền từ đâu; nguồn quỹ; tiền quỹ từ đâu; nguồn tiền; hình thành từ; được hình thành; nguồn nào; lấy từ đâu', 'quỹ bảo hiểm y tế', '33'),
    ('quản lý quỹ', 'quản lý quỹ bảo hiểm y tế; sử dụng quỹ; phân bổ quỹ; đầu tư quỹ', 'quỹ bảo hiểm y tế', '34; 35'),
    ('kiểm toán quỹ', 'kiểm toán', 'quỹ bảo hiểm y tế', '10'),
    # ---------- Quyền, nghĩa vụ, xử lý vi phạm ----------
    ('quyền của người tham gia', 'quyền lợi người tham gia; quyền của tôi; được quyền gì; có quyền gì; có những quyền; những quyền gì; quyền gì; quyền lợi gì', 'nghĩa vụ của người tham gia', '36'),
    ('nghĩa vụ của người tham gia', 'nghĩa vụ; trách nhiệm người tham gia; phải làm gì; bổn phận', 'quyền của người tham gia', '37'),
    ('trách nhiệm của người sử dụng lao động', 'công ty phải làm gì; trách nhiệm công ty; trách nhiệm doanh nghiệp; công ty có trách nhiệm; doanh nghiệp có trách nhiệm', 'người sử dụng lao động; chậm đóng', '38; 39'),
    ('khiếu nại, tố cáo', 'khiếu nại; tố cáo; phản ánh; tố giác; khiếu kiện; không đồng ý', 'tranh chấp; thanh tra', '47; 36.6'),
    ('tranh chấp', 'mâu thuẫn; kiện tụng', 'khiếu nại, tố cáo', '48'),
    ('thanh tra', 'thanh tra bảo hiểm y tế', 'xử lý vi phạm', '46'),
    ('xử lý vi phạm', 'bị phạt; phạt; xử phạt; vi phạm; chế tài; bị xử lý; xử lý thế nào; bị xử lý thế nào', 'hành vi bị nghiêm cấm; trốn đóng', '49'),
    ('hành vi bị nghiêm cấm', 'cấm; nghiêm cấm; không được làm; gian lận; giả mạo', 'xử lý vi phạm; thu hồi thẻ', '11'),
    ('cơ quan bảo hiểm xã hội', 'bảo hiểm xã hội; bhxh; cơ quan bảo hiểm', 'cấp thẻ; thanh toán chi phí', '40; 41'),
    ('trách nhiệm của cơ quan bảo hiểm xã hội', 'bảo hiểm xã hội có trách nhiệm; bhxh có trách nhiệm; bảo hiểm xã hội phải làm gì', 'cơ quan bảo hiểm xã hội', '41'),
    ('cơ sở giáo dục', 'trường học; nhà trường; trường đại học; trường lập danh sách', 'học sinh, sinh viên; cấp thẻ', '7b; 17.1'),
    ('ủy ban nhân dân', 'ubnd; chính quyền địa phương; ủy ban xã', 'cấp thẻ', '8; 17.1'),
    ('bộ y tế', 'trách nhiệm của bộ y tế', 'cơ quan quản lý nhà nước', '6'),
    ('cơ quan quản lý nhà nước', 'quản lý nhà nước; cơ quan quản lý', 'bộ y tế', '5'),
    ('nguyên tắc bảo hiểm y tế', 'nguyên tắc; chia sẻ rủi ro', 'chính sách của nhà nước', '3'),
    ('chính sách của nhà nước', 'chính sách; nhà nước khuyến khích', 'nguyên tắc bảo hiểm y tế', '4'),
    ('giải thích từ ngữ', 'là gì; nghĩa là gì; định nghĩa; khái niệm; hiểu như thế nào; được hiểu là', '', '2'),
    ('hiệu lực thi hành', 'có hiệu lực; khi nào áp dụng; ngày hiệu lực', 'điều khoản chuyển tiếp', '51'),
    ('điều khoản chuyển tiếp', 'chuyển tiếp; thẻ cũ', 'hiệu lực thi hành', '50'),
]


def doc_van_ban():
    ws = load_workbook(GOC / 'du_lieu' / 'van_ban.xlsx').active
    ds = []
    for r in list(ws.iter_rows(values_only=True))[1:]:
        bai_bo = 'được bãi bỏ' in str(r[5])[:20]
        ds.append((f'{r[2]}.{r[4]}', str(r[2]), tach_tu(f'{r[3]} {r[5]}'), bai_bo))
    return ds


def tach_ds(s):
    return [x.strip() for x in str(s or '').split(';') if x.strip()]


def vi_tri(tk, cach_noi_khac, gan_tay, van_ban, chi_gan_tay=False):
    kq = set()
    for cv in ([] if chi_gan_tay else [tk] + tach_ds(cach_noi_khac)):   # dò tự động (khớp đúng chữ)
        cum = tach_tu(cv)
        for ma, _, tu, _b in van_ban:
            if _tim_cum(cum, tu) >= 0:
                kq.add(ma)
    for g in tach_ds(gan_tay):                               # gán tay
        if '.' in g:
            kq.add(g)
        else:
            kq.update(ma for ma, dieu, _, _b in van_ban if dieu == g)
    # bỏ Khoản không có thật (ví dụ gán tay sai) và Khoản đã bãi bỏ
    co_that = {ma for ma, _, _t, bai_bo in van_ban if not bai_bo}
    return sorted(kq & co_that, key=lambda m: (int(''.join(c for c in m.split('.')[0] if c.isdigit())), m))


def gop_bo_sung(goc: list) -> list:
    """Gộp phần bổ sung (tu_khoa_bo_sung.py) vào danh sách gốc, bỏ cách nói trùng."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from tu_khoa_bo_sung import THEM_CACH_NOI, TU_KHOA_MOI
    ds = []
    goc = list(goc) + list(TU_KHOA_MOI)          # cách nói bổ sung áp cho cả từ khóa gốc lẫn từ khóa thêm mới
    for tk, cnk, lq, gt in goc:
        if tk in THEM_CACH_NOI:
            them_c, them_v = THEM_CACH_NOI[tk]
            cnk = '; '.join(dict.fromkeys(tach_ds(cnk) + tach_ds(them_c)))
            gt = '; '.join(dict.fromkeys(tach_ds(gt) + tach_ds(them_v)))
        ds.append((tk, cnk, lq, gt))
    thieu = set(THEM_CACH_NOI) - {t[0] for t in goc}
    if thieu:
        print('  Cảnh báo: bổ sung cho từ khóa không có:', thieu)
    return ds


def main():
    global TU_KHOA
    TU_KHOA = gop_bo_sung(TU_KHOA)
    vb = doc_van_ban()
    ten = {t[0] for t in TU_KHOA}
    wb = Workbook(); ws = wb.active; ws.title = 'tu_khoa'
    ws.append(['tu_khoa', 'cach_noi_khac', 'lien_quan_toi', 'nam_o_dieu', 'vi_tri_chinh'])
    loi = []
    for tk, cnk, lq, gt in TU_KHOA:
        for x in tach_ds(lq):
            if x not in ten:
                loi.append(f'"{tk}" liên quan tới "{x}" nhưng "{x}" không có trong danh sách')
        ws.append([tk, cnk, lq, '; '.join(vi_tri(tk, cnk, gt, vb)),
                   '; '.join(vi_tri(tk, cnk, gt, vb, chi_gan_tay=True))])
    for c, w in zip('ABCDE', [32, 70, 50, 60, 40]):
        ws.column_dimensions[c].width = w
    wb.save(GOC / 'du_lieu' / 'tu_khoa.xlsx')
    print(f'Đã tạo {len(TU_KHOA)} từ khóa.')
    for l in loi:
        print('  Cảnh báo:', l)


if __name__ == '__main__':
    main()
