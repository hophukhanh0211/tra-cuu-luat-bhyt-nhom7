"""Câu trả lời bằng lời thường cho từng Khoản của Luật BHYT (văn bản hợp nhất 40/VBHN-VPQH).

Mỗi câu tóm tắt đúng nội dung Khoản, không thêm ý ngoài luật. Ô "Kết luận" trên web dùng câu này
để trả lời thẳng người hỏi, kèm trích nguyên văn điểm liên quan.
Chạy: python cong_cu/tra_loi_khoan.py  ->  du_lieu/tra_loi_khoan.xlsx
"""
from pathlib import Path

import pandas as pd

TRA_LOI = {
    # Điều 1–11: quy định chung
    '1.1': 'Luật BHYT quy định về đối tượng tham gia, mức đóng, cách đóng, thẻ BHYT, quyền lợi được hưởng, '
           'khám chữa bệnh, thanh toán chi phí, quỹ BHYT và quyền, trách nhiệm của các bên.',
    '1.2': 'Luật áp dụng cho mọi tổ chức, cá nhân trong nước và tổ chức, cá nhân nước ngoài tại Việt Nam có liên quan đến BHYT.',
    '1.3': 'Luật này không áp dụng cho bảo hiểm y tế mang tính kinh doanh (bảo hiểm sức khỏe thương mại của công ty bảo hiểm).',
    '2.0': 'Điều 2 giải thích các từ ngữ dùng trong Luật BHYT.',
    '2.1': 'BHYT là bảo hiểm BẮT BUỘC do Nhà nước tổ chức, không vì lợi nhuận, dùng để chăm sóc sức khỏe cho người tham gia.',
    '2.2': 'BHYT toàn dân nghĩa là mọi đối tượng theo Luật đều tham gia BHYT.',
    '2.3': 'Quỹ BHYT hình thành từ tiền đóng BHYT và các nguồn thu hợp pháp khác; dùng để trả chi phí khám chữa bệnh '
           'cho người tham gia và chi phí quản lý của cơ quan bảo hiểm xã hội.',
    '2.4': 'Người sử dụng lao động gồm cơ quan nhà nước, đơn vị sự nghiệp, doanh nghiệp, hợp tác xã, hộ kinh doanh, '
           'các tổ chức (kể cả tổ chức nước ngoài tại Việt Nam) có trách nhiệm đóng BHYT cho người lao động.',
    '2.5': 'Nơi đăng ký khám chữa bệnh ban đầu là cơ sở y tế đầu tiên bạn đăng ký và được ghi trên thẻ BHYT.',
    '2.6': 'Giám định BHYT là việc cơ quan bảo hiểm xã hội kiểm tra dịch vụ y tế có hợp lý không để làm căn cứ thanh toán.',
    '2.7': 'Hộ gia đình tham gia BHYT là những người cùng đăng ký thường trú hoặc cùng tạm trú tại một chỗ ở hợp pháp.',
    '2.8': 'Gói dịch vụ y tế cơ bản là các dịch vụ y tế thiết yếu do quỹ BHYT chi trả, phù hợp khả năng của quỹ.',
    '2.9': 'Mức tham chiếu là mức tiền do Chính phủ quyết định, dùng để tính mức đóng và mức hưởng BHYT của một số đối tượng.',
    '3.1': 'Nguyên tắc của BHYT là chia sẻ rủi ro giữa những người tham gia.',
    '3.2': 'Mức đóng BHYT tính theo % tiền lương tháng đóng bảo hiểm xã hội, lương hưu, trợ cấp hoặc mức tham chiếu.',
    '3.3': 'Mức hưởng BHYT phụ thuộc mức độ bệnh, nhóm đối tượng và thời gian tham gia BHYT.',
    '3.4': 'Chi phí khám chữa bệnh do quỹ BHYT và người tham gia cùng chi trả.',
    '3.5': 'Quỹ BHYT được quản lý tập trung, công khai, minh bạch, cân đối thu chi và được Nhà nước bảo hộ.',
    '4.1': 'Nhà nước đóng hoặc hỗ trợ tiền đóng BHYT cho người có công với cách mạng và một số nhóm đối tượng xã hội.',
    '4.2': 'Nhà nước ưu đãi hoạt động đầu tư từ quỹ BHYT; nguồn thu và tiền sinh lời của quỹ được miễn thuế.',
    '4.3': 'Nhà nước tạo điều kiện để tổ chức, cá nhân tham gia BHYT hoặc đóng BHYT cho người khác.',
    '4.4': 'Nhà nước khuyến khích đầu tư công nghệ, kỹ thuật tiên tiến trong quản lý BHYT.',
    '5.1': 'Chính phủ thống nhất quản lý nhà nước về BHYT.',
    '5.2': 'Bộ Y tế chịu trách nhiệm trước Chính phủ về quản lý nhà nước về BHYT.',
    '5.3': 'Các bộ, cơ quan ngang bộ phối hợp với Bộ Y tế quản lý BHYT trong phạm vi của mình.',
    '5.4': 'Ủy ban nhân dân các cấp quản lý nhà nước về BHYT tại địa phương.',
    '6.0': 'Bộ Y tế chủ trì, phối hợp với các bộ, ngành thực hiện các nhiệm vụ về BHYT nêu trong Điều 6.',
    '6.1': 'Bộ Y tế ban hành hoặc trình ban hành chính sách, pháp luật về BHYT và giải pháp tăng năng lực khám chữa bệnh BHYT cho y tế cơ sở.',
    '6.2': 'Bộ Y tế xây dựng chiến lược, kế hoạch tổng thể phát triển BHYT.',
    '6.3': 'Bộ Y tế ban hành quy trình, hướng dẫn chuyên môn khám chữa bệnh, quy định chuyển đổi số và liên thông kết quả xét nghiệm giữa các cơ sở BHYT.',
    '6.4': 'Bộ Y tế ban hành hoặc trình ban hành giải pháp bảo đảm cân đối quỹ BHYT.',
    '6.5': 'Bộ Y tế tuyên truyền, phổ biến chính sách, pháp luật về BHYT.',
    '6.6': 'Bộ Y tế chỉ đạo, hướng dẫn triển khai chế độ BHYT.',
    '6.7': 'Bộ Y tế thanh tra, kiểm tra, xử lý vi phạm và giải quyết khiếu nại, tố cáo về BHYT.',
    '6.8': 'Bộ Y tế theo dõi, đánh giá, tổng kết hoạt động BHYT.',
    '6.9': 'Bộ Y tế tổ chức nghiên cứu khoa học và hợp tác quốc tế về BHYT.',
    '6.10': 'Bộ Y tế ban hành gói dịch vụ y tế cơ bản do quỹ BHYT chi trả.',
    '7.1': 'Bộ Tài chính phối hợp với Bộ Y tế xây dựng chính sách tài chính liên quan đến BHYT.',
    '7.2': 'Bộ Tài chính thanh tra, kiểm tra chế độ tài chính của BHYT và quỹ BHYT.',
    '7a.1': 'Bộ Lao động - Thương binh và Xã hội chỉ đạo việc xác định, quản lý các đối tượng tham gia BHYT do Bộ này quản lý.',
    '7a.2': 'Bộ Lao động - Thương binh và Xã hội thanh tra, kiểm tra việc tham gia BHYT của người sử dụng lao động và người lao động.',
    '7a.3': 'Trách nhiệm của Bộ Lao động - Thương binh và Xã hội thực hiện theo quy định của Chính phủ từ ngày 01/7/2026.',
    '7b.1': 'Bộ Giáo dục và Đào tạo chỉ đạo việc xác định, quản lý học sinh, sinh viên và người nước ngoài học bổng tham gia BHYT.',
    '7b.2': 'Bộ Giáo dục và Đào tạo thanh tra, kiểm tra việc tham gia BHYT của học sinh, sinh viên do Bộ quản lý.',
    '7b.3': 'Bộ Giáo dục và Đào tạo hướng dẫn xây dựng y tế trường học để chăm sóc sức khỏe ban đầu cho trẻ em, học sinh, sinh viên.',
    '7c.1': 'Bộ Quốc phòng, Bộ Công an quản lý, lập danh sách tham gia BHYT cho quân nhân, công an và thân nhân thuộc diện Bộ quản lý.',
    '7c.2': 'Bộ Quốc phòng, Bộ Công an lập danh sách đề nghị cấp thẻ BHYT cho thân nhân quân nhân, công an gửi cơ quan bảo hiểm xã hội.',
    '7c.3': 'Bộ Quốc phòng, Bộ Công an thanh tra, kiểm tra việc tham gia BHYT của các đối tượng do Bộ quản lý.',
    '7c.4': 'Bộ Quốc phòng, Bộ Công an hướng dẫn bệnh viện quân đội, công an ký hợp đồng khám chữa bệnh BHYT với cơ quan bảo hiểm xã hội.',
    '8.1': 'Ủy ban nhân dân các cấp chỉ đạo thực hiện BHYT, bảo đảm kinh phí đóng BHYT cho người được ngân sách đóng hoặc hỗ trợ, '
           'tuyên truyền và xử lý vi phạm, khiếu nại về BHYT.',
    '8.2': 'Ủy ban nhân dân tỉnh, thành phố còn phải xây dựng bộ máy, nguồn lực quản lý BHYT tại địa phương.',
    '8.3': 'Ủy ban nhân dân cấp xã lập danh sách tham gia BHYT theo hộ gia đình và lập danh sách cấp thẻ BHYT cho trẻ em '
           'cùng lúc với làm giấy khai sinh.',
    '9.1': 'Cơ quan bảo hiểm xã hội là nơi thực hiện chế độ BHYT, quản lý và sử dụng quỹ BHYT.',
    '9.2': 'Chính phủ quy định chức năng, nhiệm vụ và tổ chức của cơ quan bảo hiểm xã hội trong thực hiện BHYT.',
    '10.1': 'Kiểm toán nhà nước kiểm toán quỹ BHYT 3 năm một lần và báo cáo Quốc hội; có thể kiểm toán đột xuất khi được yêu cầu.',
    '10.2': 'Hằng năm, Kiểm toán nhà nước kiểm toán khoản chi tổ chức và hoạt động BHYT.',
    '11.1': 'Nghiêm cấm chậm đóng, trốn đóng BHYT.',
    '11.2': 'Nghiêm cấm gian lận, làm giả hồ sơ hoặc thẻ BHYT.',
    '11.3': 'Nghiêm cấm dùng tiền đóng BHYT, quỹ BHYT sai mục đích.',
    '11.4': 'Nghiêm cấm cản trở, gây khó khăn hoặc làm thiệt hại đến quyền, lợi ích hợp pháp của người tham gia BHYT.',
    '11.5': 'Nghiêm cấm cố ý báo cáo sai sự thật, cung cấp sai thông tin, số liệu về BHYT.',
    '11.6': 'Nghiêm cấm lợi dụng chức vụ, chuyên môn để làm trái quy định về BHYT.',
    # Điều 12: đối tượng
    '12.1': 'Nhóm do người sử dụng lao động và người lao động đóng gồm: người làm việc theo hợp đồng lao động từ đủ 1 tháng, '
            'người quản lý doanh nghiệp, người nước ngoài có hợp đồng từ đủ 12 tháng, chủ hộ kinh doanh có đăng ký, '
            'cán bộ, công chức, viên chức, người hoạt động không chuyên trách cấp xã, công nhân quốc phòng, công an và thân nhân của họ.',
    '12.2': 'Nhóm do cơ quan bảo hiểm xã hội đóng gồm: người hưởng lương hưu, trợ cấp mất sức lao động; người nghỉ hưởng trợ cấp '
            'tai nạn lao động, bệnh nghề nghiệp, ốm đau dài ngày, thai sản từ 14 ngày trở lên trong tháng; người hưởng trợ cấp thất nghiệp.',
    '12.3': 'Nhóm do ngân sách nhà nước đóng gồm: quân nhân, công an, người có công, cựu chiến binh, đại biểu Quốc hội và HĐND, '
            'trẻ em dưới 6 tuổi, thân nhân liệt sĩ, người hiến bộ phận cơ thể, người thuộc hộ nghèo, người dân tộc thiểu số '
            'ở vùng khó khăn, người sống ở xã đảo, người hưởng trợ cấp xã hội hằng tháng, người từ 75 tuổi hưởng trợ cấp tuất…',
    '12.4': 'Nhóm được ngân sách nhà nước HỖ TRỢ một phần mức đóng gồm: người thuộc hộ cận nghèo, học sinh, sinh viên, '
            'người tham gia bảo vệ an ninh trật tự ở cơ sở, hộ làm nông, lâm, ngư, diêm nghiệp có mức sống trung bình, '
            'nhân viên y tế thôn bản, người hoạt động không chuyên trách ở thôn, Nghệ nhân, nạn nhân mua bán người.',
    '12.5': 'Nhóm tự đóng BHYT gồm: người tham gia theo hộ gia đình, người sống trong cơ sở từ thiện, tôn giáo, '
            'người lao động nghỉ không lương hoặc tạm hoãn hợp đồng, và những người không thuộc các nhóm khác.',
    '12.6': 'Ngoài 5 nhóm trên, còn các đối tượng khác do luật, pháp lệnh quy định.',
    '12.7': 'Chính phủ quy định thêm đối tượng khác, gồm đối tượng đã được pháp luật quy định trước 01/01/2025.',
    # Điều 13–15: mức đóng, căn cứ, cách đóng
    '13.1': 'Người lao động có hợp đồng lao động, cán bộ, công chức, viên chức đóng tối đa 6% tiền lương tháng: '
            'người sử dụng lao động đóng 2/3, người lao động đóng 1/3. Người quản lý không hưởng lương và chủ hộ kinh doanh tự đóng tối đa 6%.',
    '13.2': 'Cơ quan bảo hiểm xã hội đóng cho người hưởng lương hưu (tối đa 6% lương hưu), người nghỉ hưởng trợ cấp '
            '(6% mức tham chiếu) và người hưởng trợ cấp thất nghiệp (6% tiền trợ cấp).',
    '13.3': 'Ngân sách nhà nước đóng tối đa 6% (theo tiền lương hoặc mức tham chiếu) cho nhóm do ngân sách đóng. '
            'Nhóm được hỗ trợ (học sinh, sinh viên, hộ cận nghèo…) tự đóng tối đa 6% mức tham chiếu và được ngân sách hỗ trợ một phần.',
    '13.4': 'Người tự đóng (theo hộ gia đình hoặc cá nhân) đóng tối đa 6% mức tham chiếu mỗi tháng.',
    '13.5': 'Người thuộc nhiều đối tượng cùng lúc thì đóng theo đối tượng xếp trước trong Điều 12; một số trường hợp được tự chọn '
            '(ví dụ người được hỗ trợ đóng chọn mức hỗ trợ cao nhất).',
    '13.6': 'Đóng theo hộ gia đình được giảm dần: người thứ nhất đóng tối đa 6% mức tham chiếu; người thứ hai, ba, tư đóng 70%, 60%, 50% '
            'mức của người thứ nhất; từ người thứ năm đóng 40%.',
    '13.7': 'Chính phủ quy định cụ thể mức đóng, mức hỗ trợ đóng và trách nhiệm đóng của các đối tượng khác.',
    '14.1': 'Người hưởng lương theo chế độ Nhà nước đóng BHYT dựa trên lương theo ngạch bậc, quân hàm và các phụ cấp chức vụ, thâm niên.',
    '14.2': 'Người lao động hưởng lương theo doanh nghiệp đóng BHYT dựa trên tiền lương, tiền công ghi trong hợp đồng lao động.',
    '14.3': 'Người hưởng lương hưu, trợ cấp mất sức, trợ cấp thất nghiệp đóng BHYT dựa trên chính khoản lương hưu, trợ cấp đó.',
    '14.4': 'Các đối tượng còn lại đóng BHYT dựa trên mức tham chiếu.',
    '14.5': 'Tiền lương tối đa để tính đóng BHYT là 20 lần mức tham chiếu.',
    '15.1': 'Hằng tháng, công ty đóng BHYT cho người lao động và trích phần của người lao động từ tiền lương để nộp cùng lúc vào quỹ.',
    '15.2': 'Doanh nghiệp, hợp tác xã nông, lâm, ngư, diêm nghiệp trả lương theo sản phẩm, khoán được đóng hằng tháng, 3 tháng hoặc 6 tháng một lần.',
    '15.3': 'Hằng tháng, cơ quan bảo hiểm xã hội đóng BHYT cho người hưởng lương hưu, trợ cấp vào quỹ.',
    '15.4': 'Hằng quý, đơn vị cấp học bổng đóng BHYT cho người nước ngoài học tại Việt Nam.',
    '15.5': 'Hằng quý, ngân sách nhà nước chuyển tiền đóng và hỗ trợ đóng BHYT vào quỹ.',
    '15.6': 'Người tham gia theo hộ gia đình, tổ chức, cá nhân đóng theo định kỳ 3 tháng, 6 tháng hoặc 12 tháng.',
    '15.7': 'Người quản lý doanh nghiệp không hưởng lương và chủ hộ kinh doanh đóng trực tiếp cho cơ quan bảo hiểm xã hội '
            'hằng tháng, 3 tháng hoặc 6 tháng một lần.',
    '15.8': 'Hạn chót để công ty đóng BHYT là ngày cuối cùng của tháng tiếp theo (đóng hằng tháng), '
            'hoặc ngày cuối của tháng ngay sau chu kỳ (đóng 3 hoặc 6 tháng).',
    # Điều 16–20: thẻ BHYT
    '16.1': 'Thẻ BHYT có mã số riêng, là căn cứ để được hưởng quyền lợi BHYT. Thẻ điện tử (ví dụ trên VssID) và thẻ giấy có giá trị như nhau.',
    '16.2': 'Mỗi người chỉ được cấp một mã số BHYT.',
    '16.3': 'Thời điểm thẻ có giá trị: người lao động, người do BHXH hoặc ngân sách đóng tham gia lần đầu thì có giá trị ngay từ ngày đóng; '
            'tham gia liên tục thì thẻ mới nối tiếp thẻ cũ; người tự đóng, hộ gia đình, học sinh sinh viên tham gia lần đầu hoặc '
            'gián đoạn từ 90 ngày thì thẻ có giá trị sau 30 ngày kể từ ngày đóng đủ; trẻ dưới 6 tuổi dùng đến khi đủ 72 tháng tuổi.',
    '16.4': 'Thẻ BHYT KHÔNG dùng được khi: thẻ hết hạn, thẻ bị sửa chữa, tẩy xóa, hoặc người có tên trên thẻ không tiếp tục tham gia BHYT.',
    '16.5': 'Bảo hiểm xã hội Việt Nam ban hành mẫu thẻ BHYT sau khi Bộ Y tế đồng ý.',
    '17.1': 'Hồ sơ cấp thẻ gồm tờ khai tham gia lần đầu và danh sách tham gia: công ty lập cho người lao động trong 30 ngày, '
            'Ủy ban nhân dân xã lập theo hộ gia đình, nhà trường lập cho học sinh, sinh viên, Bộ Quốc phòng, Bộ Công an lập cho quân nhân, công an.',
    '17.2': 'Trong 5 ngày làm việc kể từ khi nhận đủ hồ sơ, cơ quan bảo hiểm xã hội phải cấp thẻ BHYT.',
    '17.3': 'Chính phủ quy định việc cấp thẻ BHYT bản giấy và bản điện tử.',
    '18.1': 'Thẻ BHYT được cấp lại khi bị mất.',
    '18.2': 'Người bị mất thẻ phải làm đơn đề nghị cấp lại thẻ.',
    '18.3': 'Trong 7 ngày làm việc kể từ khi nhận đơn, cơ quan bảo hiểm xã hội phải cấp lại thẻ. Trong lúc chờ, bạn vẫn được hưởng quyền lợi BHYT.',
    '18.4': 'Khoản này đã được bãi bỏ.',
    '19.1': 'Thẻ BHYT được đổi khi: thẻ rách, nát, hỏng; thay đổi nơi đăng ký khám chữa bệnh ban đầu; hoặc thông tin trên thẻ bị sai.',
    '19.2': 'Hồ sơ đổi thẻ gồm đơn đề nghị đổi thẻ và thẻ BHYT cũ.',
    '19.3': 'Trong 7 ngày làm việc kể từ khi nhận đủ hồ sơ, cơ quan bảo hiểm xã hội phải đổi thẻ. Trong lúc chờ, bạn vẫn được hưởng quyền lợi BHYT.',
    '19.4': 'Đổi thẻ do rách, nát, hỏng thì phải nộp phí; mức phí do Bộ trưởng Bộ Tài chính quy định.',
    '20.1': 'Thẻ BHYT bị thu hồi khi: gian lận để được cấp thẻ, người có tên trên thẻ không tiếp tục tham gia, hoặc bị cấp trùng thẻ.',
    '20.2': 'Dùng thẻ BHYT của người khác đi khám thì thẻ bị tạm giữ; chủ thẻ phải đến nhận lại thẻ và nộp phạt.',
    # Điều 21–23: quyền lợi
    '21.1': 'Quỹ BHYT trả chi phí: khám chữa bệnh (kể cả khám từ xa, tại nhà), phục hồi chức năng, khám thai định kỳ, sinh con, '
            'một số dịch vụ phòng bệnh, quản lý bệnh mạn tính, khám sức khỏe định kỳ và khám sàng lọc; thuốc, dịch vụ kỹ thuật, '
            'thiết bị, máu trong danh mục; và vận chuyển người bệnh cho một số đối tượng khi nằm viện hoặc cấp cứu phải chuyển viện.',
    '21.2': 'Bộ trưởng Bộ Y tế ban hành danh mục thuốc, thiết bị, dịch vụ kỹ thuật được BHYT chi trả và tỷ lệ, điều kiện thanh toán.',
    '21.3': 'Chính phủ quy định việc thanh toán chi phí vận chuyển người bệnh, phạm vi hưởng của quân nhân, công an và lộ trình '
            'các dịch vụ phòng bệnh, khám sức khỏe định kỳ.',
    '22.1': 'Khám đúng nơi đăng ký hoặc đúng chuyển viện thì quỹ BHYT trả: 100% cho quân nhân, công an, người có công, trẻ dưới 6 tuổi, '
            'hộ nghèo, người hưởng trợ cấp xã hội…; 100% khi chi phí một lần khám thấp hơn mức Chính phủ quy định, khi khám ở trạm y tế '
            'và cơ sở cấp ban đầu, hoặc khi tham gia 5 năm liên tục và tiền cùng chi trả trong năm vượt 6 lần mức tham chiếu; '
            '95% cho người hưởng lương hưu, thân nhân người có công, hộ cận nghèo; 80% cho các đối tượng khác (người lao động, học sinh, sinh viên…).',
    '22.2': 'Người thuộc nhiều đối tượng thì được hưởng theo đối tượng có quyền lợi cao nhất.',
    '22.3': 'Người đăng ký khám ban đầu ở bệnh viện cấp cơ bản hoặc chuyên sâu mà chuyển nơi tạm trú, lưu trú thì được khám ở cơ sở '
            'cấp cơ bản tại nơi ở mới và vẫn được hưởng mức như khám đúng tuyến.',
    '22.4': 'Tự đi khám không đúng nơi đăng ký (trái tuyến) thì vẫn được quỹ trả theo tỷ lệ của mức hưởng: 100% ở trạm y tế, cấp ban đầu, '
            'nội trú cấp cơ bản, cơ sở trước đây là tuyến huyện, hoặc khi điều trị bệnh hiếm, hiểm nghèo, cần phẫu thuật; '
            'từ 50% đến 100% khi khám ngoại trú ở cấp cơ bản; 40% khi nằm viện (nội trú) ở cấp chuyên sâu; '
            'ở bệnh viện trước đây là tuyến tỉnh: 100% nội trú, 50% ngoại trú.',
    '22.5': 'Cấp cứu thì được hưởng đủ 100% mức hưởng ở BẤT KỲ cơ sở khám chữa bệnh nào.',
    '22.5a': 'Khám sức khỏe định kỳ hoặc khám sàng lọc miễn phí theo Luật Phòng bệnh được quỹ trả 100% chi phí lượt khám, theo đối tượng và lộ trình ưu tiên.',
    '22.6': 'Chính phủ quy định chi tiết mức hưởng của quân nhân, công an và mức hưởng khi khám theo yêu cầu.',
    '23.1': 'BHYT không trả lại những chi phí đã được ngân sách nhà nước chi trả.',
    '23.2': 'BHYT không trả chi phí điều dưỡng, an dưỡng tại cơ sở điều dưỡng, an dưỡng.',
    '23.3': 'BHYT không trả tiền khám sức khỏe (ví dụ khám xin việc, thi bằng lái), trừ khám sức khỏe định kỳ và khám sàng lọc.',
    '23.4': 'BHYT không trả xét nghiệm, chẩn đoán thai không nhằm điều trị (ví dụ xem giới tính thai nhi).',
    '23.5': 'BHYT không trả kỹ thuật hỗ trợ sinh sản (thụ tinh nhân tạo…), dịch vụ kế hoạch hóa gia đình, nạo hút thai, phá thai; '
            'trừ trường hợp phải đình chỉ thai do bệnh lý của thai nhi hoặc sản phụ.',
    '23.6': 'BHYT không trả chi phí dịch vụ thẩm mỹ (làm đẹp như tiêm botox, nâng mũi, cắt mí…).',
    '23.7': 'BHYT không trả điều trị lác (lé) và tật khúc xạ của mắt (cận, viễn, loạn thị) cho người từ đủ 18 tuổi trở lên.',
    '23.8': 'BHYT không trả thiết bị y tế thay thế: chân tay giả, mắt giả, răng giả, kính mắt, máy trợ thính, phương tiện trợ giúp vận động.',
    '23.9': 'BHYT không trả chi phí khám chữa bệnh, phục hồi chức năng trong trường hợp thảm họa.',
    '23.10': 'Khoản này đã được bãi bỏ.',
    '23.11': 'BHYT không trả chi phí chữa nghiện ma túy, nghiện rượu hoặc chất gây nghiện khác.',
    '23.12': 'Khoản này đã được bãi bỏ.',
    '23.13': 'BHYT không trả chi phí giám định y khoa, giám định pháp y, giám định pháp y tâm thần.',
    '23.14': 'BHYT không trả chi phí khi tham gia thử nghiệm lâm sàng, nghiên cứu khoa học.',
    # Điều 24–32: khám chữa bệnh, thanh toán
    '24.0': 'Cơ sở khám chữa bệnh BHYT là bệnh viện, phòng khám có ký hợp đồng khám chữa bệnh BHYT với cơ quan bảo hiểm xã hội.',
    '25.1': 'Hợp đồng khám chữa bệnh BHYT là thỏa thuận giữa cơ quan bảo hiểm xã hội và cơ sở y tế về cung cấp dịch vụ và thanh toán chi phí.',
    '25.2': 'Hợp đồng gồm: đối tượng phục vụ, phạm vi dịch vụ, cách thanh toán, quyền và trách nhiệm hai bên, thời hạn, trách nhiệm khi vi phạm '
            'và điều kiện thay đổi, chấm dứt hợp đồng.',
    '25.3': 'Việc thay đổi, tạm dừng, chấm dứt hợp đồng không được làm gián đoạn việc khám chữa bệnh của người có BHYT.',
    '25.4': 'Chính phủ quy định chi tiết và mẫu hợp đồng khám chữa bệnh BHYT.',
    '26.1': 'Bạn được đăng ký khám chữa bệnh ban đầu tại cơ sở cấp ban đầu hoặc cấp cơ bản, và được đổi nơi đăng ký trong 15 ngày đầu của mỗi quý.',
    '26.2': 'Số thẻ đăng ký tại mỗi cơ sở được phân bổ cân đối theo nhu cầu người dân và khả năng của cơ sở.',
    '26.3': 'Bộ trưởng Bộ Y tế quy định chi tiết việc đăng ký khám ban đầu, kể cả trường hợp được đăng ký tại bệnh viện cấp chuyên sâu.',
    '26.4': 'Bộ trưởng Bộ Công an, Bộ Quốc phòng quy định việc đăng ký khám ban đầu cho người do Bộ mình quản lý.',
    '27.1': 'Việc chuyển người bệnh giữa các cơ sở (chuyển viện, chuyển tuyến) dựa trên yêu cầu chuyên môn và khả năng của cơ sở.',
    '27.2': 'Bộ trưởng Bộ Y tế quy định việc chuyển người bệnh mạn tính về nơi khám ban đầu để điều trị, theo dõi và dùng thuốc đã kê.',
    '27.3': 'Bộ trưởng Bộ Công an, Bộ Quốc phòng quy định việc chuyển người bệnh giữa các cơ sở thuộc Bộ mình.',
    '28.1': 'Khi đi khám bằng BHYT, bạn phải xuất trình thông tin thẻ BHYT (thẻ giấy, ứng dụng hoặc căn cước có gắn BHYT) và giấy tờ tùy thân. '
            'Trẻ dưới 6 tuổi chưa có thẻ thì xuất trình giấy tờ hợp pháp khác. Cấp cứu thì được xuất trình trước khi kết thúc đợt điều trị.',
    '28.2': 'Khi cần khám lại, bạn được cơ sở y tế hẹn khám lại theo thủ tục của Bộ Y tế.',
    '28.3': 'Khi đang nằm viện mà phải chuyển cơ sở khác, nơi chuyển phải làm hồ sơ chuyển cơ sở khám chữa bệnh.',
    '29.1': 'Giám định BHYT gồm: kiểm tra thủ tục khám chữa bệnh, kiểm tra việc chỉ định điều trị, dùng thuốc, vật tư, và xác định chi phí.',
    '29.2': 'Giám định BHYT phải chính xác, công khai, minh bạch.',
    '29.3': 'Cơ quan bảo hiểm xã hội thực hiện giám định và chịu trách nhiệm về kết quả.',
    '30.1': 'Quỹ thanh toán với cơ sở y tế theo 3 cách: theo định suất, theo giá dịch vụ, theo nhóm chẩn đoán.',
    '30.2': 'Chính phủ quy định chi tiết việc áp dụng các phương thức thanh toán.',
    '31.1': 'Cơ quan bảo hiểm xã hội thanh toán chi phí với cơ sở y tế theo hợp đồng khám chữa bệnh BHYT.',
    '31.2': 'Cơ quan bảo hiểm xã hội thanh toán TRỰC TIẾP cho người bệnh khi: khám ở nơi không có hợp đồng BHYT, khám không đúng thủ tục '
            'Điều 28 (ví dụ không kịp xuất trình thẻ), hoặc trường hợp đặc biệt khác do Chính phủ quy định.',
    '31.3': 'Khi bệnh viện không có sẵn thuốc, thiết bị hoặc xét nghiệm thuộc phạm vi BHYT, bệnh viện được nhận thuốc điều chuyển hoặc '
            'chuyển người bệnh, mẫu xét nghiệm sang cơ sở khác, và vẫn được BHYT thanh toán.',
    '31.4': 'Chính phủ quy định việc điều chuyển thuốc giữa các cơ sở, việc thanh toán cho quân nhân, công an và người dân vùng biên giới, biển đảo.',
    '31.5': 'Chính phủ quy định chi tiết việc thanh toán trực tiếp và điều chuyển thuốc, thiết bị.',
    '32.1': 'Hằng quý, cơ quan bảo hiểm xã hội tạm ứng cho cơ sở y tế 90% chi phí theo quyết toán quý trước.',
    '32.2': 'Cơ sở y tế gửi đề nghị thanh toán hằng tháng và quyết toán hằng quý; cơ quan bảo hiểm xã hội thông báo kết quả trong 30 ngày '
            '(quý 4 là 60 ngày) và thanh toán trong 10 ngày sau đó.',
    '32.3': 'Trường hợp bạn tự trả tiền trước rồi đề nghị thanh toán trực tiếp, cơ quan bảo hiểm xã hội phải trả cho bạn trong 40 ngày '
            'kể từ khi nhận đủ hồ sơ.',
    # Điều 33–35: quỹ
    '33.1': 'Quỹ BHYT hình thành từ tiền đóng BHYT.',
    '33.2': 'Quỹ BHYT có thêm tiền sinh lời từ hoạt động đầu tư của quỹ.',
    '33.3': 'Quỹ BHYT nhận tài trợ, viện trợ của tổ chức, cá nhân trong và ngoài nước.',
    '33.4': 'Quỹ BHYT có các nguồn thu hợp pháp khác.',
    '34.1': 'Quỹ BHYT được quản lý tập trung, công khai, minh bạch trong hệ thống bảo hiểm xã hội; Hội đồng quản lý bảo hiểm xã hội chịu trách nhiệm quản lý quỹ.',
    '34.2': 'Chính phủ quy định việc quản lý quỹ và nguồn tài chính khi quỹ mất cân đối thu chi.',
    '34.3': 'Hằng năm, Chính phủ báo cáo Quốc hội về quản lý và sử dụng quỹ BHYT.',
    '35.1': '92% tiền đóng BHYT dành cho khám chữa bệnh; 8% dành cho quỹ dự phòng và chi quản lý, trong đó ít nhất 4% cho quỹ dự phòng.',
    '35.2': 'Tiền nhàn rỗi của quỹ BHYT được đầu tư theo quy định của Luật Bảo hiểm xã hội.',
    '35.3': 'Nếu thu cho khám chữa bệnh lớn hơn chi trong năm, phần dư được đưa vào quỹ dự phòng.',
    '35.4': 'Nếu thu nhỏ hơn chi trong năm, Bảo hiểm xã hội Việt Nam bù từ quỹ dự phòng.',
    '35.5': 'Chính phủ quy định chi tiết việc phân bổ, sử dụng quỹ và chi tổ chức, hoạt động BHYT.',
    # Điều 36–45: quyền và trách nhiệm
    '36.1': 'Quyền của người tham gia: được cấp thẻ BHYT khi đã đóng BHYT.',
    '36.2': 'Quyền của người tham gia: được đăng ký nơi khám chữa bệnh ban đầu.',
    '36.3': 'Quyền của người tham gia: được khám bệnh, chữa bệnh bằng BHYT.',
    '36.4': 'Quyền của người tham gia: được cơ quan bảo hiểm xã hội thanh toán chi phí khám chữa bệnh theo chế độ BHYT.',
    '36.5': 'Quyền của người tham gia: được yêu cầu cơ quan bảo hiểm xã hội, bệnh viện giải thích, cung cấp thông tin về chế độ BHYT.',
    '36.6': 'Quyền của người tham gia: được khiếu nại, tố cáo hành vi vi phạm pháp luật về BHYT.',
    '37.1': 'Nghĩa vụ của người tham gia: đóng BHYT đầy đủ, đúng hạn.',
    '37.2': 'Nghĩa vụ của người tham gia: dùng thẻ đúng mục đích, không cho người khác mượn thẻ BHYT.',
    '37.3': 'Nghĩa vụ của người tham gia: làm đúng thủ tục khám chữa bệnh (xuất trình thẻ và giấy tờ tùy thân).',
    '37.4': 'Nghĩa vụ của người tham gia: chấp hành quy định, hướng dẫn của cơ quan bảo hiểm xã hội và cơ sở y tế.',
    '37.5': 'Nghĩa vụ của người tham gia: tự trả phần chi phí khám chữa bệnh ngoài phần quỹ BHYT chi trả.',
    '38.1': 'Tổ chức, cá nhân đóng BHYT được yêu cầu cơ quan bảo hiểm xã hội giải thích, cung cấp thông tin về chế độ BHYT.',
    '38.2': 'Tổ chức, cá nhân đóng BHYT được khiếu nại, tố cáo hành vi vi phạm pháp luật về BHYT.',
    '39.1': 'Tổ chức, cá nhân đóng BHYT phải lập hồ sơ đề nghị cấp thẻ.',
    '39.2': 'Tổ chức, cá nhân đóng BHYT phải đóng đầy đủ, đúng hạn.',
    '39.3': 'Công ty, tổ chức phải giao thẻ hoặc báo kết quả cấp thẻ cho người tham gia trong 3 ngày làm việc kể từ khi nhận được.',
    '39.4': 'Tổ chức, cá nhân đóng BHYT phải cung cấp đầy đủ thông tin, tài liệu về BHYT khi cơ quan bảo hiểm xã hội hoặc người lao động yêu cầu.',
    '39.5': 'Tổ chức, cá nhân đóng BHYT phải chấp hành thanh tra, kiểm tra về BHYT.',
    '40.1': 'Cơ quan bảo hiểm xã hội được yêu cầu công ty, người tham gia cung cấp thông tin, tài liệu về BHYT.',
    '40.2': 'Cơ quan bảo hiểm xã hội được kiểm tra hợp đồng khám chữa bệnh, giám định BHYT, thu hồi hoặc tạm giữ thẻ BHYT.',
    '40.3': 'Cơ quan bảo hiểm xã hội được yêu cầu bệnh viện cung cấp hồ sơ, bệnh án để giám định.',
    '40.4': 'Cơ quan bảo hiểm xã hội được TỪ CHỐI thanh toán chi phí khám chữa bệnh không đúng quy định hoặc không đúng hợp đồng.',
    '40.5': 'Cơ quan bảo hiểm xã hội được yêu cầu người gây thiệt hại cho người có BHYT hoàn trả chi phí mà quỹ đã chi.',
    '40.6': 'Cơ quan bảo hiểm xã hội được kiến nghị sửa đổi chính sách và xử lý vi phạm về BHYT.',
    '41.1': 'Cơ quan bảo hiểm xã hội phải tuyên truyền, phổ biến chính sách BHYT.',
    '41.2': 'Cơ quan bảo hiểm xã hội phải tổ chức để hộ gia đình đóng BHYT thuận lợi tại đại lý, hướng dẫn hồ sơ, thủ tục đơn giản '
            'và rà soát để tránh cấp trùng thẻ.',
    '41.3': 'Cơ quan bảo hiểm xã hội thu tiền đóng BHYT và cấp thẻ BHYT.',
    '41.4': 'Cơ quan bảo hiểm xã hội quản lý, sử dụng quỹ BHYT.',
    '41.5': 'Cơ quan bảo hiểm xã hội ký hợp đồng khám chữa bệnh BHYT với các cơ sở y tế.',
    '41.6': 'Cơ quan bảo hiểm xã hội thanh toán chi phí khám chữa bệnh BHYT.',
    '41.7': 'Cơ quan bảo hiểm xã hội cung cấp thông tin về các cơ sở khám BHYT và hướng dẫn bạn chọn nơi khám ban đầu.',
    '41.8': 'Cơ quan bảo hiểm xã hội kiểm tra việc thực hiện hợp đồng và giám định BHYT.',
    '41.9': 'Cơ quan bảo hiểm xã hội bảo vệ quyền lợi người tham gia và giải quyết kiến nghị, khiếu nại, tố cáo về BHYT.',
    '41.10': 'Cơ quan bảo hiểm xã hội lưu hồ sơ, xác định thời gian tham gia BHYT để bảo đảm quyền lợi và xây dựng cơ sở dữ liệu BHYT.',
    '41.11': 'Cơ quan bảo hiểm xã hội làm thống kê, báo cáo và hướng dẫn nghiệp vụ BHYT.',
    '41.12': 'Cơ quan bảo hiểm xã hội đào tạo nghiệp vụ, nghiên cứu khoa học và hợp tác quốc tế về BHYT.',
    '42.1': 'Bệnh viện được yêu cầu cơ quan bảo hiểm xã hội cung cấp thông tin về người tham gia và kinh phí khám chữa bệnh.',
    '42.2': 'Bệnh viện được tạm ứng kinh phí và được thanh toán chi phí theo hợp đồng đã ký.',
    '42.3': 'Bệnh viện được kiến nghị cơ quan nhà nước xử lý vi phạm về BHYT.',
    '43.1': 'Bệnh viện phải khám chữa bệnh có chất lượng, thủ tục đơn giản, thuận tiện cho người có BHYT.',
    '43.2': 'Bệnh viện phải cung cấp hồ sơ bệnh án khi được yêu cầu; với hồ sơ thanh toán trực tiếp thì cung cấp trong 5 ngày làm việc.',
    '43.3': 'Bệnh viện phải tạo điều kiện cho việc giám định và cùng tuyên truyền chế độ BHYT.',
    '43.4': 'Bệnh viện phải phát hiện, báo cáo việc dùng thẻ BHYT sai và phối hợp thu hồi, tạm giữ thẻ.',
    '43.5': 'Bệnh viện phải quản lý, sử dụng kinh phí từ quỹ BHYT đúng quy định.',
    '43.6': 'Bệnh viện phải thống kê, báo cáo về BHYT.',
    '43.7': 'Bệnh viện phải lập bảng kê chi phí khám chữa bệnh BHYT và chịu trách nhiệm về tính chính xác.',
    '43.8': 'Bạn có quyền yêu cầu bệnh viện cung cấp bảng kê chi phí khám chữa bệnh của mình.',
    '43.9': 'Bệnh viện phải bảo đảm đủ điều kiện hoạt động khám chữa bệnh BHYT theo luật và hợp đồng.',
    '44.1': 'Công đoàn và tổ chức đại diện người sử dụng lao động được yêu cầu cung cấp thông tin về BHYT của người lao động.',
    '44.2': 'Công đoàn và tổ chức đại diện người sử dụng lao động được kiến nghị xử lý vi phạm BHYT làm ảnh hưởng quyền lợi người lao động.',
    '45.1': 'Công đoàn và tổ chức đại diện người sử dụng lao động phải tuyên truyền pháp luật BHYT cho người lao động.',
    '45.2': 'Công đoàn và tổ chức đại diện người sử dụng lao động tham gia xây dựng, kiến nghị sửa đổi chính sách BHYT.',
    '45.3': 'Công đoàn giám sát việc thi hành BHYT, đôn đốc công ty đóng BHYT cho người lao động và tham gia giải quyết trốn đóng, nợ đóng.',
    # Điều 46–52: thanh tra, khiếu nại, xử lý vi phạm
    '46.0': 'Thanh tra y tế thực hiện thanh tra chuyên ngành về BHYT.',
    '47.0': 'Khiếu nại, tố cáo về BHYT được giải quyết theo pháp luật về khiếu nại, tố cáo.',
    '48.1': 'Tranh chấp BHYT là tranh chấp về quyền, nghĩa vụ giữa người tham gia, người đóng BHYT, cơ quan bảo hiểm xã hội và bệnh viện.',
    '48.2': 'Tranh chấp BHYT trước hết các bên tự hòa giải; hòa giải không thành thì được khởi kiện ra Tòa án.',
    '48a.0': 'Chậm đóng BHYT là hành vi của công ty (người sử dụng lao động) thuộc một trong các trường hợp dưới đây.',
    '48a.1': 'Công ty bị coi là chậm đóng khi chưa đóng hoặc đóng chưa đủ tiền BHYT sau hạn chót.',
    '48a.2': 'Công ty bị coi là chậm đóng khi không lập hoặc lập thiếu danh sách người lao động tham gia BHYT trong 60 ngày sau hạn.',
    '48a.3': 'Trường hợp có lý do chính đáng không bị coi là trốn đóng thì được tính là chậm đóng.',
    '48b.1': 'Công ty bị coi là TRỐN ĐÓNG khi: sau 60 ngày vẫn không lập hoặc lập thiếu danh sách người lao động; khai lương đóng BHYT thấp hơn thực tế; '
             'hoặc không đóng, đóng thiếu sau 60 ngày kể từ hạn chót dù đã bị đôn đốc.',
    '48b.2': 'Chính phủ quy định chi tiết và các trường hợp có lý do chính đáng thì không bị coi là trốn đóng.',
    '49.1': 'Vi phạm pháp luật BHYT thì tùy mức độ bị kỷ luật, phạt hành chính hoặc truy cứu trách nhiệm hình sự; gây thiệt hại thì phải bồi thường.',
    '49.2': 'Công ty chậm đóng BHYT phải đóng đủ số tiền còn thiếu, nộp thêm 0,03%/ngày trên số tiền chậm đóng, bị phạt hành chính '
            'và không được xét thi đua, khen thưởng.',
    '49.3': 'Công ty trốn đóng BHYT phải đóng đủ, nộp thêm 0,03%/ngày, bị phạt hành chính hoặc truy cứu trách nhiệm hình sự, '
            'và không được xét thi đua, khen thưởng.',
    '49.4': 'Nếu công ty chậm đóng, trốn đóng làm bạn không có thẻ BHYT, công ty phải HOÀN TRẢ toàn bộ chi phí khám chữa bệnh '
            'trong phạm vi quyền lợi BHYT mà bạn đã tự trả trong thời gian đó.',
    '49.5': 'Chính phủ quy định chi tiết việc xử lý chậm đóng, trốn đóng và hoàn trả chi phí cho người lao động.',
    '50.1': 'Quy định chuyển tiếp: thẻ BHYT và thẻ khám miễn phí cho trẻ dưới 6 tuổi cấp trước khi Luật có hiệu lực được dùng đến hết 31/12/2009.',
    '50.2': 'Quy định chuyển tiếp: quyền lợi của thẻ cấp trước khi Luật có hiệu lực áp dụng theo quy định cũ đến hết 31/12/2009.',
    '50.3': 'Quy định chuyển tiếp: một số đối tượng chưa bắt buộc được tự nguyện tham gia BHYT theo quy định của Chính phủ.',
    '51.1': 'Luật BHYT có hiệu lực từ ngày 01/7/2009.',
    '51.2': 'Lộ trình BHYT toàn dân được thực hiện dần cho các nhóm đối tượng từ năm 2009 đến 2014.',
    '52.0': 'Chính phủ quy định chi tiết và hướng dẫn thi hành Luật BHYT.',
}


def main():
    goc = Path(__file__).resolve().parents[1]
    vb = pd.read_excel(goc / 'du_lieu' / 'van_ban.xlsx', dtype=str)
    ma = [f'{d}.{k}' for d, k in zip(vb['dieu'], vb['khoan'])]
    thieu = [m for m in ma if m not in TRA_LOI]
    thua = [m for m in TRA_LOI if m not in ma]
    if thieu or thua:
        raise SystemExit(f'Thiếu: {thieu}\nThừa: {thua}')
    pd.DataFrame({'ma': ma, 'tra_loi': [TRA_LOI[m] for m in ma]}).to_excel(goc / 'du_lieu' / 'tra_loi_khoan.xlsx', index=False)
    print(f'Đã ghi {len(ma)} câu trả lời vào du_lieu/tra_loi_khoan.xlsx')


if __name__ == '__main__':
    main()
