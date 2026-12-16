"""Tạo file du_lieu/cau_hoi.xlsx lần đầu (bộ câu hỏi mẫu có đáp án).

Sau khi tạo, nhóm SỬA TRỰC TIẾP TRÊN EXCEL. Chạy lại sẽ GHI ĐÈ file.

Cột can_cu: các Khoản trả lời câu hỏi, dạng Điều.Khoản (12.4 = Điều 12 Khoản 4).
            Ghi chỉ số Điều (ví dụ 23) nghĩa là Khoản nào của Điều đó cũng đúng.
Cột loai:   quy định   – hỏi thẳng theo số Điều / tên Điều
            ngữ nghĩa  – hỏi bằng câu tự nhiên
            tính toán  – hỏi mức hưởng, mức đóng (có con số)
Cách chạy:  python cong_cu/tao_cau_hoi.py
"""
from pathlib import Path
import sys
from openpyxl import Workbook
sys.path.insert(0, str(Path(__file__).resolve().parent))

GOC = Path(__file__).resolve().parent.parent
NN, TT, QD = 'ngữ nghĩa', 'tính toán', 'quy định'

CAU_HOI = [
    # ---- Đối tượng tham gia ----
    ('Sinh viên có bắt buộc tham gia bảo hiểm y tế không?', 'Có. Học sinh, sinh viên là đối tượng tham gia, thuộc nhóm được ngân sách nhà nước hỗ trợ mức đóng.', '12.4', NN),
    ('Trẻ em dưới 6 tuổi có phải đóng tiền bảo hiểm y tế không?', 'Không. Trẻ em dưới 6 tuổi thuộc nhóm do ngân sách nhà nước đóng.', '12.3; 13.3', NN),
    ('Người thuộc hộ nghèo có được nhà nước đóng bảo hiểm y tế không?', 'Có. Người thuộc hộ gia đình nghèo thuộc nhóm do ngân sách nhà nước đóng.', '12.3', NN),
    ('Người thuộc hộ cận nghèo có được hỗ trợ tiền đóng bảo hiểm y tế không?', 'Có. Người thuộc hộ cận nghèo thuộc nhóm được ngân sách nhà nước hỗ trợ mức đóng.', '12.4', NN),
    ('Người đang hưởng lương hưu thì ai đóng bảo hiểm y tế?', 'Cơ quan bảo hiểm xã hội đóng, tối đa 6% tiền lương hưu.', '12.2; 13.2', NN),
    ('Người đang hưởng trợ cấp thất nghiệp có được đóng bảo hiểm y tế không?', 'Có. Cơ quan bảo hiểm xã hội đóng, tối đa 6% tiền trợ cấp thất nghiệp.', '12.2; 13.2', NN),
    ('Người nước ngoài học tập tại Việt Nam có học bổng của nhà nước có được cấp bảo hiểm y tế không?', 'Có. Thuộc nhóm do ngân sách nhà nước đóng, thông qua đơn vị cấp học bổng.', '12.3; 13.3', NN),
    ('Bộ đội đang tại ngũ thì ai đóng bảo hiểm y tế?', 'Ngân sách nhà nước đóng.', '12.3; 13.3', NN),
    ('Người từ đủ 75 tuổi đang hưởng trợ cấp tuất có được nhà nước đóng bảo hiểm y tế không?', 'Có. Thuộc nhóm do ngân sách nhà nước đóng.', '12.3', NN),
    ('Người đã hiến bộ phận cơ thể có được nhà nước đóng bảo hiểm y tế không?', 'Có. Thuộc nhóm do ngân sách nhà nước đóng.', '12.3', NN),
    ('Ai phải tham gia bảo hiểm y tế theo hộ gia đình?', 'Người thuộc nhóm tự đóng, tham gia theo hình thức hộ gia đình.', '12.5; 13.4', NN),
    ('Người có công với cách mạng có được nhà nước đóng bảo hiểm y tế không?', 'Có. Thuộc nhóm do ngân sách nhà nước đóng.', '12.3', NN),
    ('Cán bộ, công chức, viên chức có phải tham gia bảo hiểm y tế không?', 'Có. Thuộc nhóm do người sử dụng lao động và người lao động cùng đóng.', '12.1', NN),
    # ---- Mức đóng, phương thức đóng ----
    ('Người lao động làm việc theo hợp đồng lao động đóng bảo hiểm y tế bao nhiêu?', 'Tối đa 6% tiền lương tháng; người sử dụng lao động đóng 2/3, người lao động đóng 1/3.', '13.1', TT),
    ('Công ty đóng bao nhiêu phần bảo hiểm y tế cho nhân viên?', 'Người sử dụng lao động đóng hai phần ba, người lao động đóng một phần ba (tổng tối đa 6% tiền lương tháng).', '13.1', TT),
    ('Mức đóng bảo hiểm y tế của sinh viên là bao nhiêu?', 'Tối đa 6% mức tham chiếu; sinh viên tự đóng và được ngân sách nhà nước hỗ trợ một phần.', '13.3', TT),
    ('Mua bảo hiểm y tế theo hộ gia đình thì người thứ hai đóng bao nhiêu?', 'Bằng 70% mức đóng của người thứ nhất.', '13.6', TT),
    ('Từ người thứ năm trong hộ gia đình đóng bảo hiểm y tế bao nhiêu?', 'Bằng 40% mức đóng của người thứ nhất.', '13.6', TT),
    ('Người thứ nhất trong hộ gia đình đóng bảo hiểm y tế bao nhiêu?', 'Tối đa 6% mức tham chiếu.', '13.6', TT),
    ('Hộ gia đình tham gia bảo hiểm y tế đóng theo mức nào?', 'Tối đa 6% mức tham chiếu; từ người thứ hai được giảm trừ mức đóng.', '13.4; 13.6', TT),
    ('Cán bộ, công chức đóng bảo hiểm y tế bao nhiêu tiền?', 'Tối đa 6% tiền lương tháng; người sử dụng lao động đóng 2/3, người lao động đóng 1/3.', '13.1', TT),
    ('Một người thuộc nhiều đối tượng tham gia bảo hiểm y tế thì đóng theo đối tượng nào?', 'Đóng theo đối tượng đầu tiên theo thứ tự tại Điều 12, trừ một số trường hợp được quy định riêng.', '13.5', NN),
    ('Tiền lương nào được dùng làm căn cứ đóng bảo hiểm y tế?', 'Tiền lương tháng theo ngạch bậc hoặc tiền lương ghi trong hợp đồng lao động; người khác thì theo mức tham chiếu.', '14', NN),
    ('Tiền lương tối đa để tính đóng bảo hiểm y tế là bao nhiêu?', '20 lần mức tham chiếu.', '14.5', TT),
    ('Đóng bảo hiểm y tế theo hộ gia đình bao lâu một lần?', 'Định kỳ 3 tháng, 6 tháng hoặc 12 tháng.', '15.6', NN),
    ('Hạn chót công ty phải đóng bảo hiểm y tế hằng tháng là khi nào?', 'Chậm nhất ngày cuối cùng của tháng tiếp theo.', '15.8', NN),
    ('Thế nào là công ty chậm đóng bảo hiểm y tế?', 'Chưa đóng hoặc đóng chưa đủ sau hạn chót, hoặc không lập danh sách đầy đủ trong thời hạn 60 ngày.', '48a', NN),
    ('Thế nào là trốn đóng bảo hiểm y tế?', 'Ví dụ: sau 60 ngày không lập danh sách đầy đủ, khai tiền lương thấp hơn quy định, không đóng sau 60 ngày dù đã được đôn đốc.', '48b.1', NN),
    ('Công ty khai lương thấp hơn thực tế để đóng ít bảo hiểm y tế có vi phạm không?', 'Có. Đăng ký tiền lương thấp hơn quy định bị coi là trốn đóng bảo hiểm y tế.', '48b.1', NN),
    ('Những hành vi nào bị nghiêm cấm trong lĩnh vực bảo hiểm y tế?', 'Chậm đóng, trốn đóng; gian lận, giả mạo hồ sơ, thẻ; sử dụng quỹ sai mục đích; …', '11', NN),
    # ---- Thẻ ----
    ('Thẻ bảo hiểm y tế bản điện tử có giá trị như bản giấy không?', 'Có. Bản điện tử và bản giấy có giá trị pháp lý như nhau.', '16.1', NN),
    ('Mỗi người được cấp mấy mã số bảo hiểm y tế?', 'Mỗi người chỉ được cấp một mã số bảo hiểm y tế.', '16.2', NN),
    ('Mới mua bảo hiểm y tế tự nguyện lần đầu thì bao lâu thẻ mới dùng được?', 'Sau 30 ngày kể từ ngày đóng đủ tiền.', '16.3', NN),
    ('Tham gia bảo hiểm y tế liên tục thì thẻ mới có giá trị từ khi nào?', 'Nối tiếp ngay sau ngày hết hạn của thẻ lần trước.', '16.3', NN),
    ('Thẻ bảo hiểm y tế của trẻ em dưới 6 tuổi có giá trị đến khi nào?', 'Đến ngày trẻ đủ 72 tháng tuổi; nếu chưa đến kỳ nhập học thì đến ngày 30/9 năm đó.', '16.3', NN),
    ('Thẻ bảo hiểm y tế hết hạn có dùng để khám bệnh được không?', 'Không. Thẻ hết thời hạn sử dụng thì không có giá trị.', '16.4', NN),
    ('Thẻ bảo hiểm y tế bị tẩy xóa có còn giá trị không?', 'Không. Thẻ bị sửa chữa, tẩy xóa không có giá trị sử dụng.', '16.4', NN),
    ('Hồ sơ cấp thẻ bảo hiểm y tế lần đầu gồm những gì?', 'Tờ khai tham gia bảo hiểm y tế và danh sách tham gia do đơn vị có trách nhiệm lập.', '17.1', NN),
    ('Sau bao lâu thì được cấp thẻ bảo hiểm y tế?', 'Trong 05 ngày làm việc kể từ ngày cơ quan bảo hiểm xã hội nhận đủ hồ sơ.', '17.2', NN),
    ('Danh sách tham gia bảo hiểm y tế của sinh viên do ai lập?', 'Do cơ sở giáo dục, cơ sở giáo dục nghề nghiệp lập.', '17.1', NN),
    ('Làm mất thẻ bảo hiểm y tế thì phải làm sao?', 'Làm đơn đề nghị cấp lại thẻ; cơ quan bảo hiểm xã hội cấp lại trong 7 ngày làm việc.', '18', NN),
    ('Trong thời gian chờ cấp lại thẻ có được hưởng bảo hiểm y tế không?', 'Có. Vẫn được hưởng quyền lợi bảo hiểm y tế.', '18.3', NN),
    ('Thẻ bảo hiểm y tế bị rách thì có được đổi không?', 'Có, được đổi thẻ nhưng phải nộp phí.', '19.1; 19.4', NN),
    ('Thông tin trên thẻ bảo hiểm y tế bị ghi sai thì làm thế nào?', 'Được đổi thẻ; hồ sơ gồm đơn đề nghị đổi thẻ và thẻ bảo hiểm y tế.', '19.1; 19.2', NN),
    ('Đổi thẻ bảo hiểm y tế có mất phí không?', 'Đổi thẻ do bị rách, nát, hỏng thì phải nộp phí.', '19.4', NN),
    ('Hồ sơ đổi thẻ bảo hiểm y tế gồm những gì?', 'Đơn đề nghị đổi thẻ và thẻ bảo hiểm y tế.', '19.2', NN),
    ('Khi nào thẻ bảo hiểm y tế bị thu hồi?', 'Khi gian lận trong cấp thẻ, người có tên trong thẻ không tiếp tục tham gia, hoặc cấp trùng thẻ.', '20.1', NN),
    ('Dùng thẻ bảo hiểm y tế của người khác đi khám thì bị xử lý thế nào?', 'Thẻ bị tạm giữ; người có thẻ phải đến nhận lại thẻ và nộp phạt.', '20.2', NN),
    ('Có được cho người khác mượn thẻ bảo hiểm y tế không?', 'Không. Người tham gia có nghĩa vụ không cho người khác mượn thẻ.', '37.2; 20.2', NN),
    # ---- Phạm vi hưởng, mức hưởng ----
    ('Bảo hiểm y tế chi trả những chi phí nào?', 'Khám bệnh, chữa bệnh, phục hồi chức năng, khám thai, sinh con; thuốc, thiết bị y tế, dịch vụ kỹ thuật trong phạm vi được hưởng; …', '21.1', NN),
    ('Đi sinh con có được bảo hiểm y tế chi trả không?', 'Có. Khám thai định kỳ và sinh con thuộc phạm vi được hưởng.', '21.1', NN),
    ('Khám bệnh từ xa có được bảo hiểm y tế thanh toán không?', 'Có. Khám bệnh, chữa bệnh từ xa thuộc phạm vi được hưởng.', '21.1', NN),
    ('Tiền xe chuyển viện có được bảo hiểm y tế trả không?', 'Chỉ một số đối tượng thuộc khoản 3 Điều 12, khi đang điều trị nội trú hoặc cấp cứu phải chuyển cơ sở.', '21.1', NN),
    ('Sinh viên khám đúng tuyến được hưởng bảo hiểm y tế bao nhiêu phần trăm?', '80% chi phí khám bệnh, chữa bệnh trong phạm vi được hưởng.', '22.1', TT),
    ('Trẻ em dưới 6 tuổi khám bệnh được bảo hiểm y tế chi trả bao nhiêu?', '100% chi phí khám bệnh, chữa bệnh.', '22.1', TT),
    ('Người hưởng lương hưu được hưởng bảo hiểm y tế bao nhiêu phần trăm?', '95% chi phí khám bệnh, chữa bệnh.', '22.1', TT),
    ('Người thuộc hộ cận nghèo đi khám được bảo hiểm y tế trả bao nhiêu?', '95% chi phí khám bệnh, chữa bệnh.', '22.1', TT),
    ('Người có công với cách mạng được hưởng bảo hiểm y tế bao nhiêu?', '100% chi phí khám bệnh, chữa bệnh.', '22.1', TT),
    ('Khám bệnh tại trạm y tế xã được bảo hiểm y tế chi trả bao nhiêu?', '100% chi phí khám bệnh, chữa bệnh tại cơ sở cấp ban đầu.', '22.1; 22.4', TT),
    ('Chi phí một lần khám thấp thì có được chi trả 100% không?', 'Có, nếu chi phí một lần khám thấp hơn mức do Chính phủ quy định.', '22.1', TT),
    ('Tham gia bảo hiểm y tế 5 năm liên tục có được hưởng 100% không?', 'Có, khi số tiền cùng chi trả trong năm lớn hơn 6 lần mức tham chiếu.', '22.1', TT),
    ('Một người thuộc nhiều đối tượng thì được hưởng quyền lợi theo đối tượng nào?', 'Theo đối tượng có quyền lợi cao nhất.', '22.2', NN),
    ('Đi cấp cứu ở bệnh viện không đúng nơi đăng ký có được hưởng bảo hiểm y tế không?', 'Có. Cấp cứu tại bất kỳ cơ sở nào cũng được hưởng 100% mức hưởng.', '22.5', NN),
    ('Tự đi khám trái tuyến ở bệnh viện tuyến tỉnh và phải nằm viện thì được hưởng bao nhiêu?', '40% mức hưởng (nội trú tại cơ sở cấp chuyên sâu), trừ một số trường hợp.', '22.4', TT),
    ('Khám trái tuyến điều trị nội trú tại bệnh viện tuyến huyện được hưởng bao nhiêu?', '100% mức hưởng (nội trú tại cơ sở cấp cơ bản).', '22.4', TT),
    ('Khám trái tuyến tại trạm y tế có được hưởng đủ bảo hiểm không?', 'Có, được 100% mức hưởng tại cơ sở cấp ban đầu.', '22.4', TT),
    ('Bị ung thư tự đi khám vượt tuyến có được hưởng đủ bảo hiểm y tế không?', 'Được 100% mức hưởng nếu thuộc bệnh hiếm, bệnh hiểm nghèo do Bộ trưởng Bộ Y tế quy định.', '22.4', NN),
    ('Sinh viên đi học xa nhà khám bệnh ở nơi tạm trú có được hưởng bảo hiểm y tế không?', 'Được khám tại cơ sở cấp cơ bản phù hợp với nơi tạm trú, lưu trú mới.', '22.3', NN),
    ('Khám sức khỏe định kỳ có được bảo hiểm y tế chi trả không?', 'Có. Khám sức khỏe định kỳ, khám sàng lọc miễn phí theo Luật Phòng bệnh được hưởng 100% (theo lộ trình).', '22.5a; 23.3', NN),
    # ---- Không được hưởng ----
    ('Khám sức khỏe để xin việc có được bảo hiểm y tế trả không?', 'Không. Khám sức khỏe không được hưởng, trừ khám sức khỏe định kỳ và khám sàng lọc.', '23.3', NN),
    ('Phẫu thuật thẩm mỹ có được bảo hiểm y tế chi trả không?', 'Không. Sử dụng dịch vụ thẩm mỹ không được hưởng bảo hiểm y tế.', '23.6', NN),
    ('Mổ mắt cận thị có được bảo hiểm y tế chi trả không?', 'Không đối với người từ đủ 18 tuổi trở lên (điều trị tật khúc xạ).', '23.7', NN),
    ('Làm răng giả có được bảo hiểm y tế thanh toán không?', 'Không. Thiết bị y tế thay thế như răng giả không được hưởng.', '23.8', NN),
    ('Mua kính mắt có được bảo hiểm y tế chi trả không?', 'Không. Kính mắt thuộc thiết bị y tế thay thế, không được hưởng.', '23.8', NN),
    ('Cai nghiện ma túy có được hưởng bảo hiểm y tế không?', 'Không.', '23.11', NN),
    ('Làm thụ tinh ống nghiệm có được bảo hiểm y tế chi trả không?', 'Không. Kỹ thuật hỗ trợ sinh sản không được hưởng bảo hiểm y tế.', '23.5', NN),
    ('Đi an dưỡng có được bảo hiểm y tế trả tiền không?', 'Không. Điều dưỡng, an dưỡng tại cơ sở điều dưỡng, an dưỡng không được hưởng.', '23.2', NN),
    ('Siêu âm xác định giới tính thai nhi có được bảo hiểm y tế trả không?', 'Không. Xét nghiệm, chẩn đoán thai không nhằm mục đích điều trị không được hưởng.', '23.4', NN),
    ('Giám định y khoa có được bảo hiểm y tế chi trả không?', 'Không.', '23.13', NN),
    ('Tham gia thử nghiệm lâm sàng có được hưởng bảo hiểm y tế không?', 'Không.', '23.14', NN),
    ('Khám chữa bệnh khi xảy ra thảm họa có được bảo hiểm y tế chi trả không?', 'Không.', '23.9', NN),
    # ---- Khám chữa bệnh ----
    ('Tôi được đăng ký khám bệnh ban đầu ở đâu?', 'Tại cơ sở khám bệnh, chữa bệnh cấp ban đầu hoặc cấp cơ bản.', '26.1', NN),
    ('Có được thay đổi nơi đăng ký khám chữa bệnh ban đầu không?', 'Có. Người tham gia có quyền thay đổi cơ sở đăng ký khám chữa bệnh ban đầu.', '26.1', NN),
    ('Đi khám bảo hiểm y tế cần mang theo giấy tờ gì?', 'Xuất trình thông tin thẻ bảo hiểm y tế và giấy tờ chứng minh nhân thân.', '28.1', NN),
    ('Được bác sĩ hẹn tái khám thì thủ tục thế nào?', 'Cơ sở khám bệnh hẹn khám lại theo thủ tục do Bộ trưởng Bộ Y tế quy định.', '28.2', NN),
    ('Việc chuyển viện giữa các bệnh viện được thực hiện khi nào?', 'Theo yêu cầu chuyên môn và khả năng đáp ứng của cơ sở khám bệnh, chữa bệnh.', '27.1', NN),
    ('Người bị bệnh mạn tính có được chuyển về nơi đăng ký ban đầu để lấy thuốc không?', 'Có. Bộ trưởng Bộ Y tế quy định việc chuyển người bệnh mạn tính về cơ sở ban đầu để điều trị, cấp thuốc.', '27.2', NN),
    # ---- Quỹ, quyền, nghĩa vụ ----
    ('Quỹ bảo hiểm y tế được hình thành từ những nguồn nào?', 'Tiền đóng bảo hiểm y tế, tiền sinh lời từ đầu tư, tài trợ, viện trợ và nguồn thu hợp pháp khác.', '33', NN),
    ('Người tham gia bảo hiểm y tế có những quyền gì?', 'Được cấp thẻ, đăng ký nơi khám ban đầu, được khám chữa bệnh, được thanh toán chi phí, yêu cầu giải thích, khiếu nại.', '36', NN),
    ('Người tham gia bảo hiểm y tế có nghĩa vụ gì?', 'Đóng đầy đủ, đúng hạn; dùng thẻ đúng mục đích; thực hiện thủ tục khám; thanh toán phần chi phí ngoài quỹ.', '37', NN),
    ('Phần chi phí bảo hiểm y tế không trả thì ai thanh toán?', 'Người tham gia tự thanh toán phần chi phí ngoài phần quỹ bảo hiểm y tế chi trả.', '37.5', NN),
    ('Muốn khiếu nại về bảo hiểm y tế thì làm thế nào?', 'Thực hiện theo quy định về khiếu nại, tố cáo về bảo hiểm y tế.', '47; 36.6', NN),
    ('Tranh chấp về bảo hiểm y tế được giải quyết thế nào?', 'Theo quy định tại Điều 48 về tranh chấp bảo hiểm y tế.', '48', NN),
    ('Vi phạm pháp luật về bảo hiểm y tế thì bị xử lý thế nào?', 'Tùy tính chất, mức độ bị xử lý kỷ luật, xử phạt hành chính hoặc truy cứu trách nhiệm hình sự.', '49', NN),
    ('Cơ quan bảo hiểm xã hội có trách nhiệm gì về bảo hiểm y tế?', 'Theo quy định tại Điều 41.', '41', NN),
    ('Công ty có trách nhiệm gì về bảo hiểm y tế của nhân viên?', 'Theo quy định tại Điều 39 về trách nhiệm của tổ chức, cá nhân đóng bảo hiểm y tế.', '39', NN),
    ('Bảo hiểm y tế toàn dân là gì?', 'Là việc các đối tượng quy định trong Luật đều tham gia bảo hiểm y tế.', '2', NN),
    ('Nguyên tắc của bảo hiểm y tế là gì?', 'Theo quy định tại Điều 3 (chia sẻ rủi ro, mức đóng theo tỷ lệ, mức hưởng theo mức độ bệnh tật…).', '3', NN),
    # ---- Hỏi theo số Điều ----
    ('Điều 12 quy định gì?', 'Đối tượng tham gia bảo hiểm y tế.', '12', QD),
    ('Điều 22 Luật Bảo hiểm y tế nói về nội dung gì?', 'Mức hưởng bảo hiểm y tế.', '22', QD),
    ('Điều 23 quy định về vấn đề gì?', 'Các trường hợp không được hưởng bảo hiểm y tế.', '23', QD),
    ('Điều 16 quy định gì?', 'Thẻ bảo hiểm y tế.', '16', QD),
    ('Nội dung Điều 13 là gì?', 'Mức đóng và trách nhiệm đóng bảo hiểm y tế.', '13', QD),
    ('Điều 26 quy định gì?', 'Đăng ký khám bệnh, chữa bệnh bảo hiểm y tế ban đầu.', '26', QD),
    ('Cho tôi xem Điều 18', 'Cấp lại thẻ bảo hiểm y tế.', '18', QD),
    ('Điều 48b quy định gì?', 'Trốn đóng bảo hiểm y tế.', '48b', QD),
    ('Khoản 4 Điều 12 quy định những đối tượng nào?', 'Nhóm được ngân sách nhà nước hỗ trợ mức đóng.', '12.4', QD),
    ('Khoản 2 Điều 37 nói gì?', 'Sử dụng thẻ bảo hiểm y tế đúng mục đích, không cho người khác mượn thẻ.', '37.2', QD),
]


from cau_hoi_pho_bien import CAU_HOI_PHO_BIEN  # noqa: E402

CAU_HOI = CAU_HOI + CAU_HOI_PHO_BIEN


def main():
    wb = Workbook(); ws = wb.active; ws.title = 'cau_hoi'
    ws.append(['stt', 'cau_hoi', 'dap_an', 'can_cu', 'loai'])
    for i, (q, a, cc, loai) in enumerate(CAU_HOI, 1):
        ws.append([i, q, a, cc, loai])
    for c, w in zip('ABCDE', [5, 70, 80, 14, 12]):
        ws.column_dimensions[c].width = w
    wb.save(GOC / 'du_lieu' / 'cau_hoi.xlsx')
    print(f'Đã tạo {len(CAU_HOI)} câu hỏi.')


if __name__ == '__main__':
    main()
