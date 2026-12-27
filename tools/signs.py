from fontTools import subset
from fontTools.ttLib import TTFont
font=TTFont('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',fontNumber=2)
options=subset.Options()
ss=subset.Subsetter(options=options)
ss.populate(text='温馨提示请勿占道水木柳园均园栋学生公寓安保值班室校园保卫岗亭宿舍区正行路业德非机动车停放处下推行请慢斜坡减速让行服务中心深圳职业技术大学东湖大运广场图书馆厚楼崇理书院信息处出入让注意餐厅体育场馆停放有序登记室管理禁止访客来取件咨询藏文教室格物园正门沙河西路号自强不息德业并进南山区左右急弯道前方沿湖路段礼让行人0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ· 限优先鸣笛')
ss.subset(font)
font.save('model/fonts/SchoolSigns.otf')
