from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS

db = SQLAlchemy()

def create_app():
    app = Flask(__name__)
    app.config.from_object('app.config.Config')
    app.secret_key = app.config['SECRET_KEY']

    db.init_app(app)
    CORS(app)

    with app.app_context():
        from app import models
        db.create_all()
        from app.models import Plan, PlanExercise

        # 创建7天计划（如果不存在）
        if Plan.query.count() == 0:
            TITLES = {1: '胸部', 2: '背部', 3: '长跑有氧', 4: '臀+腿', 5: '肩部', 6: '腹部+后腰', 7: '长跑有氧'}
            for dow in range(1, 8):
                db.session.add(Plan(day_of_week=dow, title=TITLES[dow]))
            db.session.commit()

        # 如果已有计划但没有动作数据，则播种
        if Plan.query.count() > 0 and PlanExercise.query.count() == 0:
            _seed_exercises()

    from app.routes import bp
    app.register_blueprint(bp)

    return app


def _seed_exercises():
    from app import db
    from app.models import Plan, PlanExercise

    data = [
        (1, '标准俯卧撑', 4, '10～15次', '60-90秒', '力竭前留2次，做不动改跪姿俯卧撑'),
        (1, '哑铃地面卧推', 4, '10～12次', '60-90秒', '平躺地面，控制下放，不要砸胸'),
        (1, '上斜俯卧撑(手撑凳子)', 4, '10～12次', '60-90秒', '专攻上胸，改善胸型下垂'),
        (1, '臂力棒夹胸收缩', 3, '12～15次', '60-90秒', '匀速挤压，避免脱手回弹'),
        (1, '窄距俯卧撑(顺带三头)', 3, '12次', '60-90秒', '手肘贴身体两侧'),
        (2, '单杠引体向上', 4, '尽力做', '60-90秒', '拉不动就悬垂30秒/组，沉肩不耸肩'),
        (2, '哑铃俯身划船', 4, '12次/单侧', '60-90秒', '腰背挺直，手肘向后夹背'),
        (2, '单臂哑铃划船', 3, '12次/单侧', '60-90秒', '改善左右背部不对称'),
        (2, '俯身哑铃反向飞鸟', 3, '15次', '60-90秒', '收紧中下背，改善圆肩驼背'),
        (2, '哑铃反手弯举', 3, '12次', '60-90秒', '顺带练手臂二头肌'),
        (3, '长跑10～15km', 1, '全程慢跑', '无', '慢跑节奏：能正常说话即可，全天不做力量；跑完拉伸大腿、臀部、小腿、腰背'),
        (4, '哑铃深蹲', 4, '12～15次', '90-120秒', '膝盖与脚尖同向，蹲至大腿接近平行'),
        (4, '哑铃箭步蹲', 3, '10次/单侧', '90-120秒', '重心稳定，不要磕膝盖'),
        (4, '哑铃臀桥', 4, '15次', '90-120秒', '顶峰夹紧臀部2秒，翘臀+护腰'),
        (4, '站姿提踵(练小腿)', 4, '20次', '90-120秒', '顶峰停顿收缩'),
        (4, '徒手静蹲', 3, '45秒', '90-120秒', '膝盖不超脚尖，强化膝关节稳定性'),
        (5, '哑铃站姿推举', 4, '10～12次', '60-90秒', '打造整体肩宽，不要后仰顶腰'),
        (5, '哑铃侧平举', 4, '15次', '60-90秒', '中束重点，抬至与肩平齐即可'),
        (5, '哑铃前平举', 3, '12次', '60-90秒', '锻炼肩部前束'),
        (5, '俯身哑铃后束飞鸟', 4, '15次', '60-90秒', '改善圆肩最重要动作'),
        (5, '臂力棒外展夹肩', 3, '12次', '60-90秒', '肩部收尾收紧'),
        (6, '跪姿健腹轮推出', 4, '8～12次', '45-60秒', '严禁塌腰撅屁股，新手禁止站姿'),
        (6, '平板支撑', 4, '45秒', '45-60秒', '收腹，身体一条直线'),
        (6, '哑铃俄罗斯转体', 3, '16次/左右', '45-60秒', '转体触碰地面，练侧腹'),
        (6, '小燕飞', 3, '15次', '45-60秒', '缓慢起身，强化后腰、平衡腰椎压力'),
        (6, '单杠悬垂举腿', 3, '10次', '45-60秒', '收腹抬腿，主攻下腹'),
        (7, '长跑10～15km', 1, '全程慢跑', '无', '量力调整距离，膝盖酸痛可缩短里程；全天不安排力量训练，结束全身拉伸'),
    ]

    order = {}
    for dow, name, sets, reps, rest, notes in data:
        order.setdefault(dow, 1)
        plan = Plan.query.filter_by(day_of_week=dow).first()
        if not plan:
            continue
        db.session.add(PlanExercise(
            plan_id=plan.id, name=name, target_sets=sets,
            target_reps=reps, rest_time=rest, notes=notes,
            sort_order=order[dow]
        ))
        order[dow] += 1
    db.session.commit()
