"""
22 张大阿卡纳（Major Arcana）塔罗牌数据。

每张牌包含:
  - id:           编号 0-21
  - name_cn:      中文名
  - name_en:      英文名
  - upright:      正位关键词
  - reversed:     逆位关键词
  - description:  牌面寓意简述
"""

MAJOR_ARCANA = [
    {
        "id": 0,
        "name_cn": "愚者",
        "name_en": "The Fool",
        "upright": "新的开始、自由、冒险、天真、无限可能",
        "reversed": "鲁莽、轻率、缺乏方向、犹豫不决",
        "description": "愚者代表一段全新旅程的起点。他站在悬崖边，满怀憧憬地望向远方，象征着无畏的探索精神与纯粹的可能性。",
    },
    {
        "id": 1,
        "name_cn": "魔术师",
        "name_en": "The Magician",
        "upright": "创造力、技能、意志力、专注、资源丰富",
        "reversed": "欺骗、能力不足、潜力被浪费、操纵他人",
        "description": "魔术师拥有将意念化为现实的力量。桌上摆放着四元素的象征物，代表他已具备实现目标所需的一切资源。",
    },
    {
        "id": 2,
        "name_cn": "女祭司",
        "name_en": "The High Priestess",
        "upright": "直觉、潜意识、智慧、神秘、内在觉知",
        "reversed": "忽视直觉、隐藏的秘密、情感封闭、肤浅",
        "description": "女祭司端坐于两根石柱之间，守护着潜意识的奥秘。她邀请你静下心来，倾听内心深处的声音。",
    },
    {
        "id": 3,
        "name_cn": "皇后",
        "name_en": "The Empress",
        "upright": "丰饶、母性、自然、感官享受、创造力",
        "reversed": "依赖、创造力受阻、情感贫瘠、忽视自我",
        "description": "皇后是大地之母的化身，象征着丰收、滋养和生命的繁荣。她提醒你关注生活中的美好与感官体验。",
    },
    {
        "id": 4,
        "name_cn": "皇帝",
        "name_en": "The Emperor",
        "upright": "权威、结构、纪律、稳定、领导力",
        "reversed": "专制、缺乏纪律、失控、滥用权力",
        "description": "皇帝端坐于王座之上，象征着秩序与规则的力量。他代表着通过结构和自律构建的稳固基础。",
    },
    {
        "id": 5,
        "name_cn": "教皇",
        "name_en": "The Hierophant",
        "upright": "传统、信仰、教育、指导、精神智慧",
        "reversed": "反传统、教条主义、盲目追随、被误导",
        "description": "教皇是精神导师的象征，代表着传统智慧与既定的信仰体系。他引导你寻求更深层的意义与教导。",
    },
    {
        "id": 6,
        "name_cn": "恋人",
        "name_en": "The Lovers",
        "upright": "爱情、和谐、选择、价值观一致、结合",
        "reversed": "分离、价值观冲突、不忠、错误的选择",
        "description": "恋人牌不仅代表爱情，更象征着人生中的重大选择。它提醒你回归内心，做出与真实价值观相契合的决定。",
    },
    {
        "id": 7,
        "name_cn": "战车",
        "name_en": "The Chariot",
        "upright": "胜利、意志力、掌控、决心、前进",
        "reversed": "失控、失败、方向错误、被情绪支配",
        "description": "战车象征通过坚定意志取得的胜利。黑白两只斯芬克斯代表着对相反力量的掌控，驱策你勇往直前。",
    },
    {
        "id": 8,
        "name_cn": "力量",
        "name_en": "Strength",
        "upright": "勇气、内在力量、耐心、温柔、自我控制",
        "reversed": "懦弱、自我怀疑、失控、被恐惧支配",
        "description": "力量牌展示的不是蛮力，而是以柔克刚的内在力量。女子轻柔地合上狮子的嘴，象征着用耐心和温柔驯服内心的野兽。",
    },
    {
        "id": 9,
        "name_cn": "隐士",
        "name_en": "The Hermit",
        "upright": "内省、独处、智慧、指引、探索真理",
        "reversed": "孤独、孤立、逃避现实、拒绝建议",
        "description": "隐士手持灯笼独行于山间，象征着对内在智慧的追寻。他提醒你暂时退隐，在静默中寻找答案。",
    },
    {
        "id": 10,
        "name_cn": "命运之轮",
        "name_en": "Wheel of Fortune",
        "upright": "命运转折、机遇、周期、好运、因果",
        "reversed": "厄运、失控、抗拒改变、恶性循环",
        "description": "命运之轮不停旋转，象征着世事无常与命运的更迭。它提醒你，好运即将到来，坦然接受生命中的起伏。",
    },
    {
        "id": 11,
        "name_cn": "正义",
        "name_en": "Justice",
        "upright": "公正、真相、因果报应、平衡、法律",
        "reversed": "不公、偏见、逃避责任、失衡",
        "description": "正义女神手持天平和宝剑，象征着公平与真相终将显现。她提醒你，每一个选择都有其后果，因果不虚。",
    },
    {
        "id": 12,
        "name_cn": "倒吊人",
        "name_en": "The Hanged Man",
        "upright": "牺牲、换位思考、暂停、放手、新的视角",
        "reversed": "停滞、无谓的牺牲、固执、拒绝改变",
        "description": "倒吊人自愿倒悬于树上，脸上却带着安详的表情。他以全新的视角看待世界，象征着为更高的领悟而作的暂时牺牲。",
    },
    {
        "id": 13,
        "name_cn": "死神",
        "name_en": "Death",
        "upright": "转变、结束、重生、放下过去、净化",
        "reversed": "抗拒改变、停滞不前、恐惧结束、徘徊不前",
        "description": "死神牌并非代表肉体的死亡，而是象征旧阶段的终结与新阶段的开始。它邀请你放下不再服务于你的事物，迎接蜕变。",
    },
    {
        "id": 14,
        "name_cn": "节制",
        "name_en": "Temperance",
        "upright": "平衡、调和、耐心、适度、融合",
        "reversed": "失衡、过度、缺乏耐心、冲突",
        "description": "节制天使将水在两个杯子之间流动调和，象征着对立的融合与中道。它提醒你寻找平衡，避免走极端。",
    },
    {
        "id": 15,
        "name_cn": "恶魔",
        "name_en": "The Devil",
        "upright": "欲望、束缚、物质主义、沉迷、阴影自我",
        "reversed": "挣脱束缚、觉醒、直面恐惧、重获自由",
        "description": "恶魔牌揭示了你被物质、欲望或不健康关系所束缚的状态。然而锁链其实是松的——你随时可以选择挣脱。",
    },
    {
        "id": 16,
        "name_cn": "高塔",
        "name_en": "The Tower",
        "upright": "突变、崩溃、觉醒、真相揭露、彻底的改变",
        "reversed": "逃避灾难、恐惧改变、勉强维持、推迟不可避免之事",
        "description": "高塔被闪电击中，火焰从塔顶喷涌而出。它象征着旧有结构、信念或假象的突然崩塌——破坏之后，才有重建。",
    },
    {
        "id": 17,
        "name_cn": "星星",
        "name_en": "The Star",
        "upright": "希望、信念、疗愈、灵感、宁静",
        "reversed": "绝望、失去信心、灰心、缺乏灵感",
        "description": "星星是高塔之后的慰藉。女子将水倾倒入大地与池中，象征着希望与疗愈的源泉。星空下，一切都会好起来。",
    },
    {
        "id": 18,
        "name_cn": "月亮",
        "name_en": "The Moon",
        "upright": "潜意识、幻觉、恐惧、直觉、梦境",
        "reversed": "恐惧消散、真相浮现、混乱平息、释放焦虑",
        "description": "月光之下，道路朦胧不清，潜藏着未知的恐惧与幻象。月亮牌邀请你穿越内心的迷雾，直面深藏的情绪与不安。",
    },
    {
        "id": 19,
        "name_cn": "太阳",
        "name_en": "The Sun",
        "upright": "喜悦、成功、活力、光明、自信",
        "reversed": "暂时的阴霾、缺乏自信、被压抑的快乐、延迟的成功",
        "description": "太阳是塔罗中最积极明亮的牌之一。孩童骑在白马上欢快地前行，象征着纯粹的喜悦、成功与生命的蓬勃能量。",
    },
    {
        "id": 20,
        "name_cn": "审判",
        "name_en": "Judgement",
        "upright": "觉醒、重生、召唤、反思、做出抉择",
        "reversed": "自我怀疑、拒绝召唤、逃避审判、无法释怀",
        "description": "天使吹响号角，逝者从棺中苏醒。审判牌代表一个重要的觉醒时刻——你被召唤做出影响深远的抉择，迎接新生。",
    },
    {
        "id": 21,
        "name_cn": "世界",
        "name_en": "The World",
        "upright": "完成、圆满、成就、旅程的终点、整合",
        "reversed": "未完成、缺乏完结、停滞、寻求圆满",
        "description": "世界是愚者之旅的终点，象征着圆满与完成。舞者悬浮于桂冠之中，代表一段旅程的完美收官与新的开始。",
    },
]


def get_card_by_id(card_id: int) -> dict | None:
    """根据编号获取卡牌信息。"""
    for card in MAJOR_ARCANA:
        if card["id"] == card_id:
            return card
    return None


def get_card_by_name(name: str) -> dict | None:
    """根据中文名或英文名获取卡牌信息。"""
    for card in MAJOR_ARCANA:
        if card["name_cn"] == name or card["name_en"].lower() == name.lower():
            return card
    return None
