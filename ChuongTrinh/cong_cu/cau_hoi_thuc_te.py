"""Câu hỏi THẬT của người dân về BHYT, thu thập ngày 16/12/2026 từ các trang hỏi đáp công khai:
  - Mục Hỏi – Đáp BHYT, Cổng thông tin BHXH Việt Nam: baohiemxahoi.gov.vn/hoidap (CateID=6)
  - Giao lưu trực tuyến chính sách BHXH, BHYT (baohiemxahoi.gov.vn, 2017)
  - Giao lưu trực tuyến "BHYT nhiều đổi mới vì dân" (vietnamnet.vn, 2017)
  - "Quyền lợi BHYT: những câu hỏi thường gặp" (Tuổi Trẻ / PLO, 2024)

Xử lý:
  - Viết gọn mỗi câu thành 1 câu hỏi, GIỮ cách nói của người hỏi. Bỏ tên người, số điện thoại, địa chỉ.
  - BỎ những câu luật không trả lời được: khiếu nại "đã gia hạn mà app chưa cập nhật", hỏi về mã quyền
    lợi hay tuyến của một bệnh viện cụ thể, hoặc hỏi theo quy định cũ (thông tuyến 2016).
  - Căn cứ (can_cu) do nhóm gán theo Luật BHYT hợp nhất hiện hành (VBHN 40/VBHN-VPQH).

Cách dùng (xem tao_tap_test.py): chia ngẫu nhiên làm 2 nửa với hạt giống cố định:
  - nửa A: rút cách nói đưa vào từ điển, và đưa vào kho câu hỏi mẫu (suy luận dựa trên tình huống)
  - nửa B: CẤT ĐI, làm câu gốc của tập test lần 3 (không xem trước khi chạy test)
"""

CAU_HOI_THUC_TE = [
    ('Mình không nhìn thấy thời hạn sử dụng trên thẻ BHYT, vậy khi nào thẻ hết hạn?', '16.3; 16.4'),
    ('Con dưới 6 tuổi có BHYT ở tỉnh khác, nay ở Hà Nội thì khám bệnh viện nào được coi là đúng tuyến?', '26.1; 22.3'),
    ('Người đóng bảo hiểm bị ung thư sẽ được hỗ trợ như thế nào, BHYT thanh toán ra sao?', '22.1; 22.4'),
    ('Bố tôi là thương binh, khi mổ u não được BHYT chi trả bao nhiêu phần trăm?', '22.1'),
    ('Mẹ tôi làm mất thẻ BHYT, lớn tuổi không có tài khoản điện tử thì làm sao để in lại thẻ?', '18.1; 18.2'),
    ('Bị mất thẻ BHYT sinh viên thì có cấp lại được không?', '18.1'),
    ('Tôi có thẻ BHYT diện thân nhân quân nhân, đi làm công ty có thể không đóng BHYT ở công ty để dùng thẻ cũ được không?', '13.5'),
    ('Cuối tháng chấm dứt hợp đồng lao động, thẻ BHYT công ty hết giá trị, có chuyển sang hộ gia đình để dùng tiếp được không?', '16.4; 12.5'),
    ('Đăng ký BHYT ở bệnh viện này mà cấp cứu ở bệnh viện khác không trình thẻ thì có được BHYT chi trả không?', '22.5; 28.1'),
    ('Khi đi khám chữa bệnh ở tuyến tỉnh có cần xin giấy chuyển viện nữa không?', '22.4; 27.1'),
    ('Mẹ tôi bị ung thư vú đã chuyển tuyến lên bệnh viện lớn, có phải BHYT chỉ cho chuyển tuyến 1 lần trong năm không?', '27.1'),
    ('Tôi đã tham gia BHYT đủ 5 năm liên tục, làm sao để lấy lại tiền cùng chi trả?', '22.1; 31.2'),
    ('Em bị té xe gãy 2 răng cửa, đi trồng răng có được BHYT chi trả không?', '23.8'),
    ('Tôi nằm viện đúng tuyến mà sao vẫn phải trả 20 phần trăm tiền viện phí?', '22.1'),
    ('Con dưới 6 tuổi chưa có thẻ BHYT, khai sinh ở tỉnh khác, làm sao để cấp thẻ cho bé?', '12.3; 17.1'),
    ('Em là giáo viên đang nghỉ thai sản, đến lúc sinh có được dùng BHYT như bình thường không?', '12.2; 21.1'),
    ('Em đăng ký BHYT ở phòng khám, muốn phẫu thuật polyp ở bệnh viện khác có được BHYT hỗ trợ không?', '22.4; 27.1'),
    ('Tôi đã đóng BHYT đủ 5 năm, nay đổi sang cơ quan khác đóng thì có phải tính lại từ đầu không?', '22.1; 16.3'),
    ('Có dùng BHYT khám ở bệnh viện khác nơi đăng ký ban đầu được không khi bệnh viện cũ thiếu vật tư?', '27.1; 31.3'),
    ('Mình đăng ký BHYT ở trạm y tế trường, muốn nhổ răng khôn ở bệnh viện đại học có dùng được BHYT không?', '22.4; 21.1'),
    ('Bố tôi mắc bệnh hiểm nghèo điều trị liên tục, có được hưởng quyền lợi 5 năm liên tục không, cần giấy tờ gì?', '22.1'),
    ('Muốn đóng BHYT tự nguyện để thời gian 5 năm không bị gián đoạn thì đóng thế nào?', '15.6; 16.3'),
    ('Công ty đang đóng BHYT cho tôi nhưng chưa nộp tiền nên thẻ không dùng được, muốn mua BHYT ngoài có được không?', '48a.1; 49.4'),
    ('Đi khám chỉ chụp X-quang và khám sàng lọc mà sổ ghi nhiều mục điều trị hơn 1 triệu, sao vậy?', '43.8; 36.5'),
    ('Mua BHYT ở bưu điện thì phải chờ 30 ngày mới dùng được có đúng không?', '16.3'),
    ('Anh em phải mổ nhưng bác sĩ chỉ định ở bệnh viện tư không ký hợp đồng BHYT, vậy BHYT có chi trả không?', '24; 31.2'),
    ('Mẹ em hay khám ở thành phố nhưng BHYT đăng ký ở tỉnh khác, có đổi nơi khám ban đầu được không, hồ sơ gì?', '26.1; 19.1'),
    ('Đang đóng BHYT hộ gia đình, chuyển sang BHYT bắt buộc thì thời gian đóng có được cộng dồn tiếp không?', '16.3; 22.1'),
    ('Tôi đang đóng BHXH ở công ty nhưng thuộc diện Nhà nước hỗ trợ BHYT, vậy tôi đóng theo diện nào?', '13.5'),
    ('Nhà em gần bệnh viện lớn nhưng đăng ký ở trạm y tế phường, muốn khám ở bệnh viện đó thì có cần giấy chuyển không, hưởng bao nhiêu phần trăm?', '27.1; 22.4'),
    ('Trường yêu cầu sinh viên khám sức khỏe, xét nghiệm, vậy BHYT có chi trả khám sức khỏe này không?', '23.3'),
    ('Tôi muốn chuyển nơi khám chữa bệnh ban đầu thì đăng ký thế nào?', '26.1'),
    ('Thẻ công ty đã tham gia 5 năm liên tục, nếu đổi nơi khám ban đầu thì thời gian 5 năm có bị tính lại không?', '26.1; 22.1'),
    ('Đi phòng khám có đăng ký BHYT, bác sĩ chỉ định nội soi tai mũi họng phải đóng tiền, nội soi có được BHYT thanh toán không?', '21.1'),
    ('Tôi không có giấy tờ tùy thân vì chưa làm khai sinh nhưng muốn mua BHYT tự nguyện, phải làm thủ tục gì?', '17.1'),
    ('Em đăng ký khám ở tỉnh này nhưng đi làm ở thành phố khác bị bệnh, khám ở đó có được hưởng BHYT không?', '22.3; 22.4'),
    ('Em học đại học ở thành phố, được cấp thẻ miễn phí ở quê, có dùng thẻ tại trạm y tế trên thành phố không?', '22.3; 26.1'),
    ('Tôi là người dân tộc thiểu số được Nhà nước đóng BHYT, nay xã không còn khó khăn nên không được cấp thẻ nữa, vì sao?', '12.3; 12.4'),
    ('Em mua BHYT lần đầu có được đăng ký khám ban đầu ở bệnh viện tuyến huyện không?', '26.1'),
    ('Bác sĩ báo thuốc này không có trong danh mục BHYT nên đổi thuốc khác, như vậy có đúng không?', '21.2'),
    ('Em tạm trú ở thành phố, trường đăng ký BHYT cho em ở bệnh viện quận, muốn khám đúng tuyến thì khám ở đâu?', '26.1; 22.3'),
    ('Dụng cụ mổ nội soi ở bệnh viện tỉnh, nếu đi đúng tuyến có được BHYT chi trả không?', '21.1'),
    ('Thẻ BHYT công ty làm cho, khi về quê khác tỉnh có dùng được không, được giảm bao nhiêu?', '22.3; 22.4'),
    ('Người nhà em điều trị ung thư phải tự trả 100% tiền thuốc, vì sao BHYT không chi trả?', '21.2; 31.3'),
    ('Bố tôi là quân nhân về hưu đăng ký ở bệnh viện huyện, muốn lên bệnh viện quân đội kiểm tra có cần giấy chuyển viện không?', '27.1; 22.4'),
    ('Tôi nghỉ hưu đang hưởng BHYT mức 95%, muốn được chi trả 100% thì có được không?', '22.1'),
    ('Vợ tôi là người nước ngoài mới đến Việt Nam, muốn mua BHYT thì phải đóng tiền như thế nào?', '12.5; 13.4'),
    ('Thẻ BHYT đăng ký ở tỉnh này, giờ làm việc ở tỉnh khác, khám ở bệnh viện tỉnh đó có được hưởng như đúng tuyến không?', '22.3'),
    ('Vì sao chỉ mua bảo hiểm chậm 1 ngày mà bị mất cả quá trình mua bảo hiểm nhiều năm?', '16.3; 22.1'),
    ('Vì sao phải có chi phí y tế bằng 6 tháng lương cơ sở mới được hưởng không đồng chi trả?', '22.1'),
    ('Tôi muốn mua BHYT tự nguyện gần nơi ở thì có được tự chọn nơi đăng ký khám ban đầu không?', '26.1'),
    ('Người bệnh cấp cứu vào bệnh viện lớn thì làm thế nào để được hưởng BHYT?', '22.5; 28.1'),
    ('Bố tôi đang điều trị ở bệnh viện mà không có thẻ BHYT, giờ mua thẻ thì thủ tục thế nào mới được hưởng?', '16.3; 17.1'),
    ('Có thẻ BHYT ở Hà Nội, nay chuyển vào sống ở Đà Nẵng thì khám có được hưởng như cũ không?', '22.3; 26.1'),
    ('Cơ sở khám chẩn đoán sai gây hậu quả nghiêm trọng cho người có BHYT thì Bộ Y tế chịu trách nhiệm đến đâu?', '6.3; 6.7'),
    ('Vì sao người bệnh cứ phải xin giấy chuyển tuyến?', '27.1; 22.4'),
    ('BHYT có chi trả mổ mắt cận không?', '23.7'),
    ('Cháu tôi sắp hết hạn thẻ BHYT, sắp vào lớp Một thì muốn có thẻ tiếp phải làm sao?', '12.3; 12.4'),
    ('Đã tham gia BHYT liên tục trên 5 năm, bị bệnh vẩy nến, muốn khám ở bệnh viện da liễu lớn thì làm thế nào?', '27.1; 22.4'),
    ('Ở tuyến huyện bị bệnh nặng mà đi thẳng lên tuyến tỉnh, trung ương không qua huyện thì BHYT có thanh toán 100% không?', '22.4'),
    ('Trung tâm y tế huyện không cho mẹ tôi chuyển lên bệnh viện lớn để mổ tim, nói trái tuyến không được BHYT, có đúng không?', '27.1'),
    ('BHYT chi trả phẫu thuật tim thì được hưởng mức bao nhiêu?', '22.1'),
    ('Muốn mua BHYT tự nguyện cho người thân lớn tuổi ở với tôi lâu năm nhưng không có hộ khẩu thì phải làm sao?', '2.7; 12.5'),
    ('Nếu có BHYT thì có được khám tổng quát tất cả các bệnh không, hay chỉ khám khi đau?', '23.3; 22.5a'),
    ('Đến bệnh viện xin tầm soát ung thư bằng BHYT bị từ chối, vì sao vậy?', '23.3; 22.5a'),
    ('Có thể đăng ký khám ban đầu ở bệnh viện tư nhân không?', '26.1; 24'),
    ('Tôi là cán bộ công chức, tỉnh bắt đăng ký khám ban đầu theo phân luồng, như vậy có đúng không?', '26.1; 26.2'),
    ('Tôi có quyền chọn nơi đăng ký khám ban đầu theo ý muốn không?', '26.1; 36.2'),
    ('Trước đây khám thai được miễn phí, nay phải trả thêm tiền siêu âm, vì sao?', '21.1; 22.1'),
    ('Cấp cứu chuyển đến bệnh viện trái tuyến bằng thẻ BHYT thì có được hưởng đầy đủ quyền lợi không?', '22.5'),
    ('Anh tôi ở đây hơn 10 năm chưa nhập hộ khẩu, không mua được BHYT vì phải có chứng minh, như vậy có cứng nhắc không?', '17.1; 2.7'),
    ('Người thân trên 80 tuổi là người có công nhưng hưởng tuất nên chỉ được BHYT 80%, có đúng không?', '22.1; 22.2'),
    ('Tôi đang có BHYT hộ nghèo ở địa phương, nếu đi làm đóng qua công ty thì có bị thiệt không?', '13.5; 22.2'),
    ('Nếu không dừng BHYT ở địa phương thì ở công ty có phải đóng BHYT nữa không?', '13.5'),
    ('Một người có thể vừa có thẻ ở nhà vừa có thẻ công ty không, mã số có thay đổi không?', '16.2; 13.5'),
    ('Tôi ở xã này mua BHYT hộ gia đình ở xã khác có được không?', '2.7; 12.5'),
    ('Bố tôi mất chứng minh thư nên đại lý không bán BHYT, muốn mua cho bố thì mua bao nhiêu tháng, có được giảm không?', '15.6; 13.6'),
    ('Khi nghỉ thai sản công ty báo giảm, thẻ BHYT năm mới nhận muộn, quy định cấp thẻ cho người nghỉ thai sản thế nào?', '12.2; 17.2'),
    ('Người lao động nước ngoài đóng BHYT có được chọn bệnh viện quốc tế để khám không?', '24; 26.1'),
    ('Tôi sinh mổ ở bệnh viện tư, có BHYT và bảo hiểm cá nhân, có thể yêu cầu BHYT thanh toán không?', '31.2; 21.1'),
    ('Thẻ ghi đủ 5 năm liên tục chỉ tính từ khi vào công ty mới, muốn tính đủ thì làm thủ tục gì?', '22.1; 41.10'),
    ('Tôi đăng ký khám ban đầu ở bệnh viện tuyến trung ương, khám ở tuyến dưới có được BHYT chi trả không?', '22.1; 26.3'),
    ('Nhân viên mất thẻ BHYT, trong lúc làm lại đi khám thai, có được thanh toán lại không?', '18.3; 31.2'),
    ('BHYT có chi trả chi phí trám răng sâu không?', '21.1'),
    ('Hai vợ chồng đóng BHYT bắt buộc, có hai con đi học, khi mua BHYT cho con có được giảm trừ không?', '13.6'),
    ('Vợ tôi có BHYT hộ gia đình ở tỉnh khác, nay chuyển hộ khẩu ra ở cùng tôi thì quyền lợi có ảnh hưởng gì không?', '19.1; 26.1'),
    ('Tôi đăng ký khám ban đầu ở bệnh viện tư, dự sinh ở bệnh viện tỉnh thì có được hưởng BHYT không?', '22.4; 22.5'),
    ('Phẫu thuật ở nơi khác có hóa đơn đầy đủ, về BHXH thanh toán bị từ chối vì thiếu dấu bệnh viện, có đúng không?', '31.2; 32.3'),
    ('Người lao động nghỉ ốm dài ngày, thẻ BHYT còn hạn đến cuối năm, thẻ có còn giá trị khám không?', '16.4; 12.2'),
    ('Bệnh nhân ung thư điều trị hóa chất, bệnh viện hết thuốc, gia đình tự mua theo đơn có được BHYT thanh toán không?', '31.3'),
    ('Em thuộc diện BHYT dân tộc, đi viện chưa có thẻ, bệnh viện đòi đóng tiền tạm ứng, em có phải đóng không?', '28.1; 16.3'),
    ('Sinh viên khám ở bệnh viện trung ương, mang đơn về mua thuốc nơi đăng ký ban đầu có được BHYT thanh toán không?', '27.2; 21.1'),
    ('Công ty không đóng BHXH cho tôi 3 tháng cuối nhưng lại trừ tiền BHYT, như vậy có đúng không?', '15.1; 48a.1'),
    ('Tôi thuộc hộ cận nghèo đã có BHYT, nay chuyển khẩu sang nhà chồng ở xã đảo, có được đổi quyền lợi trên thẻ không?', '19.1; 22.1'),
    ('Gia đình tôi mới tham gia BHYT tự nguyện theo hộ, khi nào thẻ bắt đầu có giá trị sử dụng?', '16.3'),
    ('Cán bộ thu tiền BHYT giữ lại thẻ còn hạn của vợ tôi để làm thẻ mới có đúng không, vợ tôi cần đi khám thì sao?', '19.3; 20.2'),
    ('Nếu nộp tiền mua tiếp BHYT tự nguyện thì bao lâu nhận được thẻ mới?', '17.2'),
    ('Thẻ BHYT ghi mốc đủ 5 năm liên tục chưa đúng, tôi phải làm thế nào để BHXH điều chỉnh?', '19.1; 41.10'),
    ('Người có công cách mạng mà đồng thời hưởng lương hưu thì hưởng BHYT theo mức nào?', '22.2'),
    ('Đã nghỉ việc muốn mua BHYT hộ gia đình, trong nhà có người hưởng hưu, học sinh thì có được giảm trừ không?', '13.6'),
    ('Sao số tiền phải trả khi ra viện cao hơn số tiền hiển thị trên app sau khi trừ BHYT?', '43.8; 37.5'),
    ('Mã số BHYT của tôi bị mất thì tra ở đâu?', '16.2; 18.1'),
    ('Thẻ BHYT hợp lệ nhưng nơi khám ban đầu ghi trên thẻ không đúng thì cần làm gì?', '19.1'),
    ('Giấy chuyển tuyến lên bệnh viện trung ương có thời hạn bao lâu?', '27.1; 28.3'),
    ('Tôi quê ở tỉnh này làm việc ở tỉnh khác, có được khám BHYT ở bệnh viện huyện ở quê không?', '22.3; 22.4'),
    ('Thẻ BHYT người thân hết hạn khi công ty chấm dứt hợp đồng, đã đóng hộ gia đình rồi thì bao giờ dùng được?', '16.3; 16.4'),
    ('Đi mổ đục thủy tinh thể, BHYT chi trả chế độ hưởng thế nào?', '22.1; 21.1'),
    ('Em là người dân tộc được cấp thẻ miễn phí hưởng 100%, đi làm công ty chỉ còn 80%, có được hưởng mức cao hơn không?', '22.2; 13.5'),
    ('Tôi hưởng BHYT thân nhân quân đội, sinh con mà bệnh viện báo thẻ chưa dùng được, sao vậy?', '16.3'),
    ('Em đã nộp BHYT qua trường nhưng kiểm tra thì thẻ lại hết hạn, phải làm sao?', '16.4; 17.2'),
    ('Em nhổ răng khôn ở bệnh viện, bệnh viện hoàn lại ít tiền, có đúng số tiền theo BHYT không?', '22.1; 43.8'),
    ('Bố mẹ tôi đóng BHYT hộ gia đình đã hết hạn, đang chờ thẻ thân nhân công an, có đóng tự nguyện 3 tháng được không?', '15.6; 13.5'),
    ('Con tôi đăng ký khám ở thành phố, về quê khám bệnh viện tỉnh rồi chuyển lên tuyến trên, khi tái khám có được BHYT không?', '28.2; 22.3'),
    ('Đăng ký khám ban đầu ở bệnh viện này, đến bệnh viện khác khám thì bị từ chối, vì sao vậy?', '22.4; 26.1'),
    ('Bệnh nhân vào cấp cứu rồi chuyển khoa, dưới 4 giờ không được thanh toán tiền giường, có hợp lý không?', '21.2; 22.5'),
]


def chia_doi():
    """-> (nửa A, nửa B), chia ngẫu nhiên cố định (hạt giống 16122026)."""
    import random
    ds = list(dict.fromkeys(CAU_HOI_THUC_TE))
    random.Random(16122026).shuffle(ds)
    k = len(ds) // 2
    return ds[:k], ds[k:]
