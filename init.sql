-- ========================================
-- 健身计划 - 数据库初始化脚本
-- 首次启动 MySQL 时自动执行
-- ========================================

SET NAMES utf8mb4;

-- 计划表
CREATE TABLE IF NOT EXISTS plans (
    id INT AUTO_INCREMENT,
    day_of_week INT NOT NULL,
    title VARCHAR(100) DEFAULT '',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 计划动作表
CREATE TABLE IF NOT EXISTS plan_exercises (
    id INT AUTO_INCREMENT,
    plan_id INT NOT NULL,
    name VARCHAR(100) NOT NULL,
    target_sets INT DEFAULT 0,
    target_reps VARCHAR(50) DEFAULT '',
    target_weight VARCHAR(50) DEFAULT '',
    rest_time VARCHAR(20) DEFAULT '',
    notes TEXT,
    sort_order INT DEFAULT 0,
    PRIMARY KEY (id),
    KEY idx_plan_id (plan_id),
    CONSTRAINT fk_plan_exercises_plan FOREIGN KEY (plan_id) REFERENCES plans(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 打卡记录表
CREATE TABLE IF NOT EXISTS records (
    id INT AUTO_INCREMENT,
    plan_id INT NOT NULL,
    record_date DATE NOT NULL,
    day_of_week INT NOT NULL,
    status VARCHAR(20) DEFAULT 'pending',
    notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_plan_date (plan_id, record_date),
    KEY idx_plan_id (plan_id),
    CONSTRAINT fk_records_plan FOREIGN KEY (plan_id) REFERENCES plans(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 打卡动作记录表
CREATE TABLE IF NOT EXISTS record_exercises (
    id INT AUTO_INCREMENT,
    record_id INT NOT NULL,
    exercise_name VARCHAR(100) NOT NULL,
    actual_sets INT DEFAULT 0,
    actual_reps VARCHAR(50) DEFAULT '',
    actual_weight VARCHAR(50) DEFAULT '',
    completed INT DEFAULT 0,
    sort_order INT DEFAULT 0,
    PRIMARY KEY (id),
    KEY idx_record_id (record_id),
    CONSTRAINT fk_record_exercises_record FOREIGN KEY (record_id) REFERENCES records(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ========================================
-- 种子数据：7 天计划
-- ========================================
DELETE FROM plan_exercises;
DELETE FROM plans;

INSERT INTO plans (id, day_of_week, title) VALUES
(1, 1, '胸部'),
(2, 2, '背部'),
(3, 3, '长跑有氧'),
(4, 4, '臀+腿'),
(5, 5, '肩部'),
(6, 6, '腹部+后腰'),
(7, 7, '长跑有氧');

ALTER TABLE plans AUTO_INCREMENT = 8;

-- ========================================
-- 种子数据：每日动作
-- ========================================

-- 周一 胸部 (plan_id=1)
INSERT INTO plan_exercises (plan_id, name, target_sets, target_reps, target_weight, rest_time, notes, sort_order) VALUES
(1, '标准俯卧撑', 4, '10～15次', '', '60-90秒', '力竭前留2次，做不动改跪姿俯卧撑', 1),
(1, '哑铃地面卧推', 4, '10～12次', '', '60-90秒', '平躺地面，控制下放，不要砸胸', 2),
(1, '上斜俯卧撑(手撑凳子)', 4, '10～12次', '', '60-90秒', '专攻上胸，改善胸型下垂', 3),
(1, '臂力棒夹胸收缩', 3, '12～15次', '', '60-90秒', '匀速挤压，避免脱手回弹', 4),
(1, '窄距俯卧撑(顺带三头)', 3, '12次', '', '60-90秒', '手肘贴身体两侧', 5);

-- 周二 背部 (plan_id=2)
INSERT INTO plan_exercises (plan_id, name, target_sets, target_reps, target_weight, rest_time, notes, sort_order) VALUES
(2, '单杠引体向上', 4, '尽力做', '', '60-90秒', '拉不动就悬垂30秒/组，沉肩不耸肩', 1),
(2, '哑铃俯身划船', 4, '12次/单侧', '', '60-90秒', '腰背挺直，手肘向后夹背', 2),
(2, '单臂哑铃划船', 3, '12次/单侧', '', '60-90秒', '改善左右背部不对称', 3),
(2, '俯身哑铃反向飞鸟', 3, '15次', '', '60-90秒', '收紧中下背，改善圆肩驼背', 4),
(2, '哑铃反手弯举', 3, '12次', '', '60-90秒', '顺带练手臂二头肌', 5);

-- 周三 长跑有氧 (plan_id=3)
INSERT INTO plan_exercises (plan_id, name, target_sets, target_reps, target_weight, rest_time, notes, sort_order) VALUES
(3, '长跑10～15km', 1, '全程慢跑', '', '无', '慢跑节奏：能正常说话即可，全天不做力量；跑完拉伸大腿、臀部、小腿、腰背', 1);

-- 周四 臀+腿 (plan_id=4)
INSERT INTO plan_exercises (plan_id, name, target_sets, target_reps, target_weight, rest_time, notes, sort_order) VALUES
(4, '哑铃深蹲', 4, '12～15次', '', '90-120秒', '膝盖与脚尖同向，蹲至大腿接近平行', 1),
(4, '哑铃箭步蹲', 3, '10次/单侧', '', '90-120秒', '重心稳定，不要磕膝盖', 2),
(4, '哑铃臀桥', 4, '15次', '', '90-120秒', '顶峰夹紧臀部2秒，翘臀+护腰', 3),
(4, '站姿提踵(练小腿)', 4, '20次', '', '90-120秒', '顶峰停顿收缩', 4),
(4, '徒手静蹲', 3, '45秒', '', '90-120秒', '膝盖不超脚尖，强化膝关节稳定性', 5);

-- 周五 肩部 (plan_id=5)
INSERT INTO plan_exercises (plan_id, name, target_sets, target_reps, target_weight, rest_time, notes, sort_order) VALUES
(5, '哑铃站姿推举', 4, '10～12次', '', '60-90秒', '打造整体肩宽，不要后仰顶腰', 1),
(5, '哑铃侧平举', 4, '15次', '', '60-90秒', '中束重点，抬至与肩平齐即可', 2),
(5, '哑铃前平举', 3, '12次', '', '60-90秒', '锻炼肩部前束', 3),
(5, '俯身哑铃后束飞鸟', 4, '15次', '', '60-90秒', '改善圆肩最重要动作', 4),
(5, '臂力棒外展夹肩', 3, '12次', '', '60-90秒', '肩部收尾收紧', 5);

-- 周六 核心腰腹 (plan_id=6)
INSERT INTO plan_exercises (plan_id, name, target_sets, target_reps, target_weight, rest_time, notes, sort_order) VALUES
(6, '跪姿健腹轮推出', 4, '8～12次', '', '45-60秒', '严禁塌腰撅屁股，新手禁止站姿', 1),
(6, '平板支撑', 4, '45秒', '', '45-60秒', '收腹，身体一条直线', 2),
(6, '哑铃俄罗斯转体', 3, '16次/左右', '', '45-60秒', '转体触碰地面，练侧腹', 3),
(6, '小燕飞', 3, '15次', '', '45-60秒', '缓慢起身，强化后腰、平衡腰椎压力', 4),
(6, '单杠悬垂举腿', 3, '10次', '', '45-60秒', '收腹抬腿，主攻下腹', 5);

-- 周日 长跑有氧 (plan_id=7)
INSERT INTO plan_exercises (plan_id, name, target_sets, target_reps, target_weight, rest_time, notes, sort_order) VALUES
(7, '长跑10～15km', 1, '全程慢跑', '', '无', '量力调整距离，膝盖酸痛可缩短里程；全天不安排力量训练，结束全身拉伸', 1);

ALTER TABLE plan_exercises AUTO_INCREMENT = 100;
