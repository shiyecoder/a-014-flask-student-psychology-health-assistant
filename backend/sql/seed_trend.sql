-- =====================================================
-- 增量种子：让"用户注册趋势"和"日记发布趋势"图表有数据
-- 仪表盘统计窗口：近7天（含今天）
-- 安全可重复执行：先清理 demo_reg_% 用户及其日记，再重新插入
-- =====================================================
USE mental_health;
SET FOREIGN_KEY_CHECKS = 0;

-- 1) 清理上次种子数据（避免重复执行后用户名冲突 / 计数翻倍）
DELETE FROM diary           WHERE user_id IN (SELECT id FROM user WHERE username LIKE 'demo_reg_%');
DELETE FROM student_profile WHERE user_id IN (SELECT id FROM user WHERE username LIKE 'demo_reg_%');
DELETE FROM user            WHERE username LIKE 'demo_reg_%';

-- 2) 插入近7天注册的学生用户（共 24 人，按天分布：2/3/4/5/4/3/3）
--    密码哈希对应明文 "123456"
INSERT INTO `user` (username, password_hash, real_name, role, status, created_at) VALUES
-- 6 天前 (2 人)
('demo_reg_01', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', '示例学生01', 'student', 1, DATE_SUB(CURDATE(), INTERVAL 6 DAY) + INTERVAL 9 HOUR),
('demo_reg_02', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', '示例学生02', 'student', 1, DATE_SUB(CURDATE(), INTERVAL 6 DAY) + INTERVAL 14 HOUR),
-- 5 天前 (3 人)
('demo_reg_03', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', '示例学生03', 'student', 1, DATE_SUB(CURDATE(), INTERVAL 5 DAY) + INTERVAL 10 HOUR),
('demo_reg_04', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', '示例学生04', 'student', 1, DATE_SUB(CURDATE(), INTERVAL 5 DAY) + INTERVAL 15 HOUR),
('demo_reg_05', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', '示例学生05', 'student', 1, DATE_SUB(CURDATE(), INTERVAL 5 DAY) + INTERVAL 20 HOUR),
-- 4 天前 (4 人)
('demo_reg_06', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', '示例学生06', 'student', 1, DATE_SUB(CURDATE(), INTERVAL 4 DAY) + INTERVAL 8 HOUR),
('demo_reg_07', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', '示例学生07', 'student', 1, DATE_SUB(CURDATE(), INTERVAL 4 DAY) + INTERVAL 11 HOUR),
('demo_reg_08', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', '示例学生08', 'student', 1, DATE_SUB(CURDATE(), INTERVAL 4 DAY) + INTERVAL 16 HOUR),
('demo_reg_09', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', '示例学生09', 'student', 1, DATE_SUB(CURDATE(), INTERVAL 4 DAY) + INTERVAL 21 HOUR),
-- 3 天前 (5 人 - 峰值)
('demo_reg_10', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', '示例学生10', 'student', 1, DATE_SUB(CURDATE(), INTERVAL 3 DAY) + INTERVAL 8 HOUR),
('demo_reg_11', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', '示例学生11', 'student', 1, DATE_SUB(CURDATE(), INTERVAL 3 DAY) + INTERVAL 10 HOUR),
('demo_reg_12', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', '示例学生12', 'student', 1, DATE_SUB(CURDATE(), INTERVAL 3 DAY) + INTERVAL 13 HOUR),
('demo_reg_13', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', '示例学生13', 'student', 1, DATE_SUB(CURDATE(), INTERVAL 3 DAY) + INTERVAL 17 HOUR),
('demo_reg_14', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', '示例学生14', 'student', 1, DATE_SUB(CURDATE(), INTERVAL 3 DAY) + INTERVAL 22 HOUR),
-- 2 天前 (4 人)
('demo_reg_15', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', '示例学生15', 'student', 1, DATE_SUB(CURDATE(), INTERVAL 2 DAY) + INTERVAL 9 HOUR),
('demo_reg_16', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', '示例学生16', 'student', 1, DATE_SUB(CURDATE(), INTERVAL 2 DAY) + INTERVAL 12 HOUR),
('demo_reg_17', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', '示例学生17', 'student', 1, DATE_SUB(CURDATE(), INTERVAL 2 DAY) + INTERVAL 15 HOUR),
('demo_reg_18', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', '示例学生18', 'student', 1, DATE_SUB(CURDATE(), INTERVAL 2 DAY) + INTERVAL 19 HOUR),
-- 昨天 (3 人)
('demo_reg_19', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', '示例学生19', 'student', 1, DATE_SUB(CURDATE(), INTERVAL 1 DAY) + INTERVAL 10 HOUR),
('demo_reg_20', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', '示例学生20', 'student', 1, DATE_SUB(CURDATE(), INTERVAL 1 DAY) + INTERVAL 14 HOUR),
('demo_reg_21', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', '示例学生21', 'student', 1, DATE_SUB(CURDATE(), INTERVAL 1 DAY) + INTERVAL 20 HOUR),
-- 今天 (3 人)
('demo_reg_22', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', '示例学生22', 'student', 1, CURDATE() + INTERVAL 8 HOUR),
('demo_reg_23', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', '示例学生23', 'student', 1, CURDATE() + INTERVAL 11 HOUR),
('demo_reg_24', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', '示例学生24', 'student', 1, CURDATE() + INTERVAL 15 HOUR);

-- 3) 给这些学生配上 student_profile（仪表盘其他模块用得到，避免 join 后空学院）
INSERT INTO student_profile (user_id, student_no, college, class_name, grade, gender)
SELECT id, CONCAT('S2026', LPAD(id, 4, '0')),
       ELT(1 + MOD(id, 5), '计算机学院', '外国语学院', '经济管理学院', '艺术学院', '机械工程学院'),
       CONCAT('2024-', LPAD(1 + MOD(id, 4), 2, '0')),
       '2024级',
       IF(MOD(id, 2) = 0, '男', '女')
FROM user WHERE username LIKE 'demo_reg_%';

-- 4) 插入近7天日记（共 31 条，按天分布：3/4/5/6/5/4/4）
--    随机选取上面的 demo 学生作为作者
INSERT INTO diary (user_id, title, content, mood_tag, privacy, likes, created_at, updated_at) VALUES
-- 6 天前 (3 条)
((SELECT id FROM user WHERE username='demo_reg_01'), '开学第一周', '今天课程不算多，状态还不错，跟室友一起去了图书馆看书。', '平静', 'public', 2, DATE_SUB(CURDATE(), INTERVAL 6 DAY) + INTERVAL 10 HOUR, DATE_SUB(CURDATE(), INTERVAL 6 DAY) + INTERVAL 10 HOUR),
((SELECT id FROM user WHERE username='demo_reg_02'), '社团招新', '加入了心理协会，认识了很多新朋友，感觉很开心。', '开心', 'public', 5, DATE_SUB(CURDATE(), INTERVAL 6 DAY) + INTERVAL 15 HOUR, DATE_SUB(CURDATE(), INTERVAL 6 DAY) + INTERVAL 15 HOUR),
((SELECT id FROM user WHERE username='demo_reg_03'), '晚自习', '复习了高数，进度有点慢，希望明天能跟上。', '焦虑', 'private', 0, DATE_SUB(CURDATE(), INTERVAL 6 DAY) + INTERVAL 22 HOUR, DATE_SUB(CURDATE(), INTERVAL 6 DAY) + INTERVAL 22 HOUR),
-- 5 天前 (4 条)
((SELECT id FROM user WHERE username='demo_reg_04'), '运动放松', '下午去操场跑了五公里，出了一身汗，整个人都轻松了。', '开心', 'public', 8, DATE_SUB(CURDATE(), INTERVAL 5 DAY) + INTERVAL 18 HOUR, DATE_SUB(CURDATE(), INTERVAL 5 DAY) + INTERVAL 18 HOUR),
((SELECT id FROM user WHERE username='demo_reg_05'), '专业课压力', '老师布置的论文有点难，担心做不完。', '焦虑', 'private', 0, DATE_SUB(CURDATE(), INTERVAL 5 DAY) + INTERVAL 21 HOUR, DATE_SUB(CURDATE(), INTERVAL 5 DAY) + INTERVAL 21 HOUR),
((SELECT id FROM user WHERE username='demo_reg_06'), '和家人通话', '妈妈打电话来关心我的情况，听她的声音心里暖暖的。', '开心', 'public', 6, DATE_SUB(CURDATE(), INTERVAL 5 DAY) + INTERVAL 12 HOUR, DATE_SUB(CURDATE(), INTERVAL 5 DAY) + INTERVAL 12 HOUR),
((SELECT id FROM user WHERE username='demo_reg_07'), '一个人的午餐', '今天室友都出去了，一个人吃饭有点孤独。', '难过', 'private', 0, DATE_SUB(CURDATE(), INTERVAL 5 DAY) + INTERVAL 13 HOUR, DATE_SUB(CURDATE(), INTERVAL 5 DAY) + INTERVAL 13 HOUR),
-- 4 天前 (5 条)
((SELECT id FROM user WHERE username='demo_reg_08'), '小组讨论', '今天的项目讨论很顺利，组员都很有想法。', '开心', 'public', 4, DATE_SUB(CURDATE(), INTERVAL 4 DAY) + INTERVAL 9 HOUR, DATE_SUB(CURDATE(), INTERVAL 4 DAY) + INTERVAL 9 HOUR),
((SELECT id FROM user WHERE username='demo_reg_09'), '失眠记录', '昨晚又睡不好，可能是想太多了。', '难过', 'private', 0, DATE_SUB(CURDATE(), INTERVAL 4 DAY) + INTERVAL 11 HOUR, DATE_SUB(CURDATE(), INTERVAL 4 DAY) + INTERVAL 11 HOUR),
((SELECT id FROM user WHERE username='demo_reg_10'), '一周复盘', '回顾这周做的事，感觉效率还可以。', '平静', 'public', 3, DATE_SUB(CURDATE(), INTERVAL 4 DAY) + INTERVAL 16 HOUR, DATE_SUB(CURDATE(), INTERVAL 4 DAY) + INTERVAL 16 HOUR),
((SELECT id FROM user WHERE username='demo_reg_11'), '心理课收获', '老师讲的情绪管理方法很实用，准备试一试。', '开心', 'public', 7, DATE_SUB(CURDATE(), INTERVAL 4 DAY) + INTERVAL 19 HOUR, DATE_SUB(CURDATE(), INTERVAL 4 DAY) + INTERVAL 19 HOUR),
((SELECT id FROM user WHERE username='demo_reg_12'), '考试焦虑', '下周有专业考试，心里有点慌。', '焦虑', 'private', 0, DATE_SUB(CURDATE(), INTERVAL 4 DAY) + INTERVAL 23 HOUR, DATE_SUB(CURDATE(), INTERVAL 4 DAY) + INTERVAL 23 HOUR),
-- 3 天前 (6 条 - 峰值)
((SELECT id FROM user WHERE username='demo_reg_13'), '阳光好天气', '今天天气特别好，去公园逛了一下午。', '开心', 'public', 9, DATE_SUB(CURDATE(), INTERVAL 3 DAY) + INTERVAL 14 HOUR, DATE_SUB(CURDATE(), INTERVAL 3 DAY) + INTERVAL 14 HOUR),
((SELECT id FROM user WHERE username='demo_reg_14'), '室友矛盾', '和室友因为小事争执，心里不太舒服。', '愤怒', 'private', 0, DATE_SUB(CURDATE(), INTERVAL 3 DAY) + INTERVAL 17 HOUR, DATE_SUB(CURDATE(), INTERVAL 3 DAY) + INTERVAL 17 HOUR),
((SELECT id FROM user WHERE username='demo_reg_01'), '电影夜', '看了一部老电影，感动得哭了。', '难过', 'public', 5, DATE_SUB(CURDATE(), INTERVAL 3 DAY) + INTERVAL 21 HOUR, DATE_SUB(CURDATE(), INTERVAL 3 DAY) + INTERVAL 21 HOUR),
((SELECT id FROM user WHERE username='demo_reg_02'), '完成作业', '终于把拖了一周的实验报告写完了。', '开心', 'public', 4, DATE_SUB(CURDATE(), INTERVAL 3 DAY) + INTERVAL 22 HOUR, DATE_SUB(CURDATE(), INTERVAL 3 DAY) + INTERVAL 22 HOUR),
((SELECT id FROM user WHERE username='demo_reg_15'), '深夜随笔', '一个人坐在阳台发呆，想了很多。', '平静', 'private', 0, DATE_SUB(CURDATE(), INTERVAL 3 DAY) + INTERVAL 23 HOUR, DATE_SUB(CURDATE(), INTERVAL 3 DAY) + INTERVAL 23 HOUR),
((SELECT id FROM user WHERE username='demo_reg_16'), '志愿活动', '参加了校园志愿服务，帮新同学搬行李。', '开心', 'public', 11, DATE_SUB(CURDATE(), INTERVAL 3 DAY) + INTERVAL 10 HOUR, DATE_SUB(CURDATE(), INTERVAL 3 DAY) + INTERVAL 10 HOUR),
-- 2 天前 (5 条)
((SELECT id FROM user WHERE username='demo_reg_17'), '健身日常', '坚持锻炼一周了，状态明显变好。', '开心', 'public', 6, DATE_SUB(CURDATE(), INTERVAL 2 DAY) + INTERVAL 8 HOUR, DATE_SUB(CURDATE(), INTERVAL 2 DAY) + INTERVAL 8 HOUR),
((SELECT id FROM user WHERE username='demo_reg_18'), '面试紧张', '明天有实习面试，压力有点大。', '焦虑', 'private', 0, DATE_SUB(CURDATE(), INTERVAL 2 DAY) + INTERVAL 13 HOUR, DATE_SUB(CURDATE(), INTERVAL 2 DAY) + INTERVAL 13 HOUR),
((SELECT id FROM user WHERE username='demo_reg_19'), '听了一首歌', '一首老歌循环了一下午，突然想起很多事。', '难过', 'public', 3, DATE_SUB(CURDATE(), INTERVAL 2 DAY) + INTERVAL 16 HOUR, DATE_SUB(CURDATE(), INTERVAL 2 DAY) + INTERVAL 16 HOUR),
((SELECT id FROM user WHERE username='demo_reg_03'), '图书馆', '在图书馆待了一整天，效率超高。', '开心', 'public', 5, DATE_SUB(CURDATE(), INTERVAL 2 DAY) + INTERVAL 19 HOUR, DATE_SUB(CURDATE(), INTERVAL 2 DAY) + INTERVAL 19 HOUR),
((SELECT id FROM user WHERE username='demo_reg_04'), '小情绪', '没什么特别的事，就是有点低落。', '难过', 'private', 0, DATE_SUB(CURDATE(), INTERVAL 2 DAY) + INTERVAL 22 HOUR, DATE_SUB(CURDATE(), INTERVAL 2 DAY) + INTERVAL 22 HOUR),
-- 昨天 (4 条)
((SELECT id FROM user WHERE username='demo_reg_20'), '面试通过', '今天接到了实习录用通知！激动！', '开心', 'public', 18, DATE_SUB(CURDATE(), INTERVAL 1 DAY) + INTERVAL 11 HOUR, DATE_SUB(CURDATE(), INTERVAL 1 DAY) + INTERVAL 11 HOUR),
((SELECT id FROM user WHERE username='demo_reg_21'), '感冒了', '可能着凉了，头有点疼，希望快点好起来。', '难过', 'private', 0, DATE_SUB(CURDATE(), INTERVAL 1 DAY) + INTERVAL 15 HOUR, DATE_SUB(CURDATE(), INTERVAL 1 DAY) + INTERVAL 15 HOUR),
((SELECT id FROM user WHERE username='demo_reg_05'), '晚饭聚餐', '和好久不见的朋友一起吃饭，聊到深夜。', '开心', 'public', 6, DATE_SUB(CURDATE(), INTERVAL 1 DAY) + INTERVAL 20 HOUR, DATE_SUB(CURDATE(), INTERVAL 1 DAY) + INTERVAL 20 HOUR),
((SELECT id FROM user WHERE username='demo_reg_06'), '一切如常', '没什么特别的，平淡的一天。', '平静', 'public', 2, DATE_SUB(CURDATE(), INTERVAL 1 DAY) + INTERVAL 22 HOUR, DATE_SUB(CURDATE(), INTERVAL 1 DAY) + INTERVAL 22 HOUR),
-- 今天 (4 条)
((SELECT id FROM user WHERE username='demo_reg_22'), '新的一天', '早起去跑步了，状态超棒。', '开心', 'public', 4, CURDATE() + INTERVAL 7 HOUR, CURDATE() + INTERVAL 7 HOUR),
((SELECT id FROM user WHERE username='demo_reg_23'), '上午摸鱼', '课上有点走神，老师讲的内容没完全跟上。', '焦虑', 'private', 0, CURDATE() + INTERVAL 10 HOUR, CURDATE() + INTERVAL 10 HOUR),
((SELECT id FROM user WHERE username='demo_reg_24'), '午休感悟', '吃完饭去操场散步，看到夕阳特别美。', '平静', 'public', 3, CURDATE() + INTERVAL 13 HOUR, CURDATE() + INTERVAL 13 HOUR),
((SELECT id FROM user WHERE username='demo_reg_07'), '今天的小确幸', '在食堂遇到了喜欢的菜，幸福感拉满。', '开心', 'public', 7, CURDATE() + INTERVAL 12 HOUR, CURDATE() + INTERVAL 12 HOUR);

SET FOREIGN_KEY_CHECKS = 1;

-- 5) 校验：应看到 24 个新用户、31 条新日记，按天分布如上
SELECT DATE(created_at) AS day, COUNT(*) AS new_users
FROM user WHERE username LIKE 'demo_reg_%'
GROUP BY DATE(created_at) ORDER BY day;

SELECT DATE(created_at) AS day, COUNT(*) AS new_diaries
FROM diary
WHERE created_at >= DATE_SUB(CURDATE(), INTERVAL 6 DAY)
GROUP BY DATE(created_at) ORDER BY day;
