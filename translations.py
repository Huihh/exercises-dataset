# -*- coding: utf-8 -*-
"""共享的中英翻译表（PDF / HTML 导出共用）"""

CATEGORY_ZH = {
    "chest": "胸部", "back": "背部", "shoulders": "肩部",
    "upper arms": "上臂", "lower arms": "前臂",
    "upper legs": "大腿", "lower legs": "小腿",
    "waist": "腰腹", "cardio": "有氧", "neck": "颈部",
}

EQUIPMENT_ZH = {
    "body weight": "自重", "cable": "绳索", "leverage machine": "杠杆机",
    "assisted": "辅助器械", "medicine ball": "药球", "stability ball": "稳定球",
    "band": "弹力带", "barbell": "杠铃", "rope": "跳绳",
    "dumbbell": "哑铃", "ez barbell": "EZ 杠铃", "sled machine": "雪橇机",
    "upper body ergometer": "上肢测功仪", "kettlebell": "壶铃",
    "olympic barbell": "奥林匹克杠铃", "weighted": "负重",
    "bosu ball": "波速球", "resistance band": "阻力带", "roller": "滚轮",
    "skierg machine": "滑雪机", "hammer": "锤子", "smith machine": "史密斯机",
    "wheel roller": "健腹轮", "stationary bike": "动感单车", "tire": "轮胎",
    "trap bar": "六角杠铃", "elliptical machine": "椭圆机",
    "stepmill machine": "阶梯机",
}

MUSCLE_ZH = {
    "abdominals": "腹肌", "abductors": "外展肌", "abs": "腹肌",
    "adductors": "内收肌", "ankle stabilizers": "踝关节稳定肌", "ankles": "脚踝",
    "back": "背部", "biceps": "肱二头肌", "brachialis": "肱肌",
    "calves": "小腿肌", "cardiovascular system": "心肺系统", "chest": "胸肌",
    "core": "核心肌群", "deltoids": "三角肌", "delts": "三角肌",
    "feet": "足部", "forearms": "前臂", "glutes": "臀肌",
    "grip muscles": "握力肌群", "groin": "腹股沟", "hamstrings": "腘绳肌",
    "hands": "手部", "hip flexors": "髋屈肌", "inner thighs": "大腿内侧",
    "latissimus dorsi": "背阔肌", "lats": "背阔肌", "levator scapulae": "肩胛提肌",
    "lower abs": "下腹肌", "lower back": "下背部", "obliques": "腹斜肌",
    "pectorals": "胸肌", "quadriceps": "股四头肌", "quads": "股四头肌",
    "rear deltoids": "后三角肌", "rhomboids": "菱形肌", "rotator cuff": "肩袖肌群",
    "serratus anterior": "前锯肌", "shins": "胫骨前肌", "shoulders": "肩部",
    "soleus": "比目鱼肌", "spine": "脊柱", "sternocleidomastoid": "胸锁乳突肌",
    "trapezius": "斜方肌", "traps": "斜方肌", "triceps": "肱三头肌",
    "upper back": "上背部", "upper chest": "上胸肌",
    "wrist extensors": "腕伸肌", "wrist flexors": "腕屈肌", "wrists": "手腕",
}


def zh_of(mapping, key):
    return mapping.get(key, key)
