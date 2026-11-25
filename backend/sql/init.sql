-- =====================================================
-- 基于情感分析的大学生心理健康助手系统 数据库初始化脚本
-- =====================================================

CREATE DATABASE IF NOT EXISTS mental_health DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE mental_health;

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- 1. 用户表
-- ----------------------------
DROP TABLE IF EXISTS `user`;
CREATE TABLE `user` (
    `id` INT PRIMARY KEY AUTO_INCREMENT,
    `username` VARCHAR(50) UNIQUE NOT NULL COMMENT '用户名',
    `password_hash` VARCHAR(256) NOT NULL COMMENT '密码哈希',
    `real_name` VARCHAR(50) COMMENT '真实姓名',
    `phone` VARCHAR(20) COMMENT '手机号',
    `email` VARCHAR(100) COMMENT '邮箱',
    `avatar` VARCHAR(256) COMMENT '头像',
    `role` VARCHAR(20) NOT NULL DEFAULT 'student' COMMENT '角色:admin/counselor/student',
    `status` TINYINT DEFAULT 1 COMMENT '状态:1启用0禁用',
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';

-- ----------------------------
-- 2. 学生信息表
-- ----------------------------
DROP TABLE IF EXISTS `student_profile`;
CREATE TABLE `student_profile` (
    `id` INT PRIMARY KEY AUTO_INCREMENT,
    `user_id` INT NOT NULL COMMENT '用户ID',
    `student_no` VARCHAR(50) COMMENT '学号',
    `college` VARCHAR(100) COMMENT '学院',
    `class_name` VARCHAR(50) COMMENT '班级',
    `grade` VARCHAR(20) COMMENT '年级',
    `gender` VARCHAR(10) COMMENT '性别',
    FOREIGN KEY (`user_id`) REFERENCES `user`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='学生信息表';

-- ----------------------------
-- 3. 咨询师信息表
-- ----------------------------
DROP TABLE IF EXISTS `counselor_profile`;
CREATE TABLE `counselor_profile` (
    `id` INT PRIMARY KEY AUTO_INCREMENT,
    `user_id` INT NOT NULL COMMENT '用户ID',
    `staff_no` VARCHAR(50) COMMENT '工号',
    `specialty` VARCHAR(256) COMMENT '擅长领域',
    `title` VARCHAR(50) COMMENT '职称',
    `bio` TEXT COMMENT '个人简介',
    FOREIGN KEY (`user_id`) REFERENCES `user`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='咨询师信息表';

-- ----------------------------
-- 4. 菜单表
-- ----------------------------
DROP TABLE IF EXISTS `menu`;
CREATE TABLE `menu` (
    `id` INT PRIMARY KEY AUTO_INCREMENT,
    `name` VARCHAR(50) NOT NULL COMMENT '菜单名称',
    `path` VARCHAR(100) COMMENT '路由路径',
    `component` VARCHAR(100) COMMENT '组件路径',
    `icon` VARCHAR(50) COMMENT '图标',
    `parent_id` INT DEFAULT 0 COMMENT '父菜单ID',
    `sort_order` INT DEFAULT 0 COMMENT '排序',
    `visible` TINYINT DEFAULT 1 COMMENT '是否可见',
    `status` TINYINT DEFAULT 1 COMMENT '状态',
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='菜单表';

-- ----------------------------
-- 5. 角色表
-- ----------------------------
DROP TABLE IF EXISTS `role`;
CREATE TABLE `role` (
    `id` INT PRIMARY KEY AUTO_INCREMENT,
    `name` VARCHAR(50) NOT NULL COMMENT '角色名称',
    `code` VARCHAR(50) UNIQUE NOT NULL COMMENT '角色编码',
    `description` VARCHAR(256) COMMENT '描述',
    `status` TINYINT DEFAULT 1 COMMENT '状态',
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='角色表';

-- ----------------------------
-- 6. 角色菜单关联表
-- ----------------------------
DROP TABLE IF EXISTS `role_menu`;
CREATE TABLE `role_menu` (
    `id` INT PRIMARY KEY AUTO_INCREMENT,
    `role_id` INT NOT NULL,
    `menu_id` INT NOT NULL,
    FOREIGN KEY (`role_id`) REFERENCES `role`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`menu_id`) REFERENCES `menu`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='角色菜单关联表';

-- ----------------------------
-- 7. 心理量表
-- ----------------------------
DROP TABLE IF EXISTS `scale`;
CREATE TABLE `scale` (
    `id` INT PRIMARY KEY AUTO_INCREMENT,
    `name` VARCHAR(100) NOT NULL COMMENT '量表名称',
    `description` TEXT COMMENT '量表描述',
    `question_count` INT DEFAULT 0 COMMENT '题目数量',
    `estimated_time` INT DEFAULT 0 COMMENT '预计用时(分钟)',
    `status` TINYINT DEFAULT 1 COMMENT '状态',
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='心理量表';

-- ----------------------------
-- 8. 量表题目
-- ----------------------------
DROP TABLE IF EXISTS `scale_question`;
CREATE TABLE `scale_question` (
    `id` INT PRIMARY KEY AUTO_INCREMENT,
    `scale_id` INT NOT NULL COMMENT '量表ID',
    `question_no` INT NOT NULL COMMENT '题号',
    `content` TEXT NOT NULL COMMENT '题目内容',
    `options` TEXT COMMENT '选项JSON',
    `factor` VARCHAR(50) COMMENT '因子名称',
    FOREIGN KEY (`scale_id`) REFERENCES `scale`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='量表题目';

-- ----------------------------
-- 9. 测评记录
-- ----------------------------
DROP TABLE IF EXISTS `assessment`;
CREATE TABLE `assessment` (
    `id` INT PRIMARY KEY AUTO_INCREMENT,
    `user_id` INT NOT NULL,
    `scale_id` INT NOT NULL,
    `answers` TEXT COMMENT '答案JSON',
    `total_score` DECIMAL(10,2) COMMENT '总分',
    `factor_scores` TEXT COMMENT '因子分JSON',
    `report` TEXT COMMENT '报告',
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (`user_id`) REFERENCES `user`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`scale_id`) REFERENCES `scale`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='测评记录';

-- ----------------------------
-- 10. 心情日记
-- ----------------------------
DROP TABLE IF EXISTS `diary`;
CREATE TABLE `diary` (
    `id` INT PRIMARY KEY AUTO_INCREMENT,
    `user_id` INT NOT NULL,
    `title` VARCHAR(200) DEFAULT '' COMMENT '日记标题',
    `content` TEXT NOT NULL COMMENT '日记内容',
    `images` TEXT COMMENT '图片JSON',
    `mood_tag` VARCHAR(20) COMMENT '心情标签',
    `privacy` VARCHAR(10) DEFAULT 'private' COMMENT 'public/private',
    `likes` INT DEFAULT 0 COMMENT '点赞数',
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (`user_id`) REFERENCES `user`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='心情日记';

-- ----------------------------
-- 11. 情感分析结果
-- ----------------------------
DROP TABLE IF EXISTS `sentiment_result`;
CREATE TABLE `sentiment_result` (
    `id` INT PRIMARY KEY AUTO_INCREMENT,
    `diary_id` INT NOT NULL,
    `score` DECIMAL(5,4) COMMENT '情感分值0-1',
    `emotion_type` VARCHAR(20) COMMENT 'positive/neutral/negative',
    `keywords` VARCHAR(512) COMMENT '关键词',
    `analyzed_at` DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (`diary_id`) REFERENCES `diary`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='情感分析结果';

-- ----------------------------
-- 12. 推荐资源
-- ----------------------------
DROP TABLE IF EXISTS `resource`;
CREATE TABLE `resource` (
    `id` INT PRIMARY KEY AUTO_INCREMENT,
    `title` VARCHAR(200) NOT NULL COMMENT '标题',
    `type` VARCHAR(20) NOT NULL COMMENT '类型:article/music/video/tip',
    `content` TEXT COMMENT '内容',
    `file_url` VARCHAR(512) COMMENT '资源文件URL',
    `file_name` VARCHAR(256) COMMENT '文件原始名称',
    `cover_image` VARCHAR(256) COMMENT '封面图',
    `category` VARCHAR(50) COMMENT '分类',
    `tags` VARCHAR(256) COMMENT '标签',
    `status` TINYINT DEFAULT 1 COMMENT '状态',
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='推荐资源';

-- ----------------------------
-- 13. 咨询师排班
-- ----------------------------
DROP TABLE IF EXISTS `schedule`;
CREATE TABLE `schedule` (
    `id` INT PRIMARY KEY AUTO_INCREMENT,
    `counselor_id` INT NOT NULL,
    `weekday` TINYINT NOT NULL COMMENT '星期1-7',
    `start_time` VARCHAR(10) NOT NULL COMMENT '开始时间',
    `end_time` VARCHAR(10) NOT NULL COMMENT '结束时间',
    `max_capacity` INT DEFAULT 3 COMMENT '最大预约数',
    FOREIGN KEY (`counselor_id`) REFERENCES `user`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='咨询师排班';

-- ----------------------------
-- 14. 预约记录
-- ----------------------------
DROP TABLE IF EXISTS `appointment`;
CREATE TABLE `appointment` (
    `id` INT PRIMARY KEY AUTO_INCREMENT,
    `student_id` INT NOT NULL,
    `counselor_id` INT NOT NULL,
    `schedule_date` DATE NOT NULL COMMENT '预约日期',
    `schedule_time` VARCHAR(50) COMMENT '预约时段',
    `reason` TEXT COMMENT '预约原因',
    `status` VARCHAR(20) DEFAULT 'pending' COMMENT 'pending/confirmed/completed/cancelled',
    `feedback` TEXT COMMENT '反馈',
    `rating` INT COMMENT '评分1-5',
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (`student_id`) REFERENCES `user`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`counselor_id`) REFERENCES `user`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='预约记录';

-- ----------------------------
-- 15. 通知消息
-- ----------------------------
DROP TABLE IF EXISTS `notification`;
CREATE TABLE `notification` (
    `id` INT PRIMARY KEY AUTO_INCREMENT,
    `user_id` INT NOT NULL,
    `title` VARCHAR(200) NOT NULL COMMENT '标题',
    `content` TEXT COMMENT '内容',
    `type` VARCHAR(20) COMMENT 'system/appointment/alert',
    `is_read` TINYINT DEFAULT 0 COMMENT '是否已读',
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (`user_id`) REFERENCES `user`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='通知消息';

-- ----------------------------
-- 16. 预警记录
-- ----------------------------
DROP TABLE IF EXISTS `alert`;
CREATE TABLE `alert` (
    `id` INT PRIMARY KEY AUTO_INCREMENT,
    `student_id` INT NOT NULL,
    `alert_type` VARCHAR(50) COMMENT 'emotion/assessment/inactive',
    `alert_level` VARCHAR(20) COMMENT 'normal/important/urgent',
    `reason` TEXT COMMENT '原因',
    `status` VARCHAR(20) DEFAULT 'active' COMMENT 'active/resolved/dismissed',
    `handled_by` INT COMMENT '处理人',
    `handle_note` TEXT COMMENT '处理备注',
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (`student_id`) REFERENCES `user`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='预警记录';

-- ----------------------------
-- 17. 预警规则配置
-- ----------------------------
DROP TABLE IF EXISTS `alert_config`;
CREATE TABLE `alert_config` (
    `id` INT PRIMARY KEY AUTO_INCREMENT,
    `name` VARCHAR(100) DEFAULT '' COMMENT '规则名称',
    `config_key` VARCHAR(50) UNIQUE NOT NULL,
    `config_value` VARCHAR(256) NOT NULL,
    `description` VARCHAR(256),
    `level` VARCHAR(20) DEFAULT '中' COMMENT '预警级别',
    `enabled` TINYINT(1) DEFAULT 1 COMMENT '是否启用',
    `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='预警规则配置';

-- ----------------------------
-- 18. 日记点赞
-- ----------------------------
DROP TABLE IF EXISTS `diary_like`;
CREATE TABLE `diary_like` (
    `id` INT PRIMARY KEY AUTO_INCREMENT,
    `diary_id` INT NOT NULL,
    `user_id` INT NOT NULL,
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (`diary_id`) REFERENCES `diary`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`user_id`) REFERENCES `user`(`id`) ON DELETE CASCADE,
    UNIQUE KEY `uk_diary_user` (`diary_id`, `user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='日记点赞';

-- ----------------------------
-- 19. 日记评论
-- ----------------------------
DROP TABLE IF EXISTS `diary_comment`;
CREATE TABLE `diary_comment` (
    `id` INT PRIMARY KEY AUTO_INCREMENT,
    `diary_id` INT NOT NULL,
    `user_id` INT NOT NULL,
    `content` TEXT NOT NULL COMMENT '评论内容',
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (`diary_id`) REFERENCES `diary`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`user_id`) REFERENCES `user`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='日记评论';

CREATE TABLE `recommendation_log` (
    `id` INT PRIMARY KEY AUTO_INCREMENT,
    `user_id` INT NOT NULL,
    `resource_id` INT NOT NULL,
    `emotion_score` FLOAT COMMENT '推荐时的情绪分值',
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (`user_id`) REFERENCES `user`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`resource_id`) REFERENCES `resource`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='推荐记录';

SET FOREIGN_KEY_CHECKS = 1;

-- =====================================================
-- 插入测试数据 (密码统一为: 123456)
-- =====================================================

-- 用户数据
INSERT INTO `user` (`id`,`username`,`password_hash`,`real_name`,`phone`,`email`,`role`,`status`,`created_at`) VALUES
(1, 'admin', 'scrypt:32768:8:1$DkTP76k9wZO524Yf$77ac98a366f427f04228c8f1b157a81d1204e55f7112f3d9f2141550b25a903f940803a1db0264eb4cf0b5727e08066849d469ac412a9693d20326f8b22e2472', '系统管理员', '13800000001', 'admin@school.edu.cn', 'admin', 1, '2026-01-05 09:00:00'),
(2, 'counselor1', 'scrypt:32768:8:1$DkTP76k9wZO524Yf$77ac98a366f427f04228c8f1b157a81d1204e55f7112f3d9f2141550b25a903f940803a1db0264eb4cf0b5727e08066849d469ac412a9693d20326f8b22e2472', '张心理', '13800000002', 'zhang@school.edu.cn', 'counselor', 1, '2026-01-08 10:30:00'),
(3, 'counselor2', 'scrypt:32768:8:1$DkTP76k9wZO524Yf$77ac98a366f427f04228c8f1b157a81d1204e55f7112f3d9f2141550b25a903f940803a1db0264eb4cf0b5727e08066849d469ac412a9693d20326f8b22e2472', '李咨询', '13800000003', 'li@school.edu.cn', 'counselor', 1, '2026-01-10 14:20:00'),
(4, 'counselor3', 'scrypt:32768:8:1$DkTP76k9wZO524Yf$77ac98a366f427f04228c8f1b157a81d1204e55f7112f3d9f2141550b25a903f940803a1db0264eb4cf0b5727e08066849d469ac412a9693d20326f8b22e2472', '王辅导', '13800000004', 'wang@school.edu.cn', 'counselor', 1, '2026-01-15 11:00:00'),
(5, 'student1', 'scrypt:32768:8:1$DkTP76k9wZO524Yf$77ac98a366f427f04228c8f1b157a81d1204e55f7112f3d9f2141550b25a903f940803a1db0264eb4cf0b5727e08066849d469ac412a9693d20326f8b22e2472', '赵小明', '13900000001', 'zhao@stu.edu.cn', 'student', 1, '2026-01-20 08:30:00'),
(6, 'student2', 'scrypt:32768:8:1$DkTP76k9wZO524Yf$77ac98a366f427f04228c8f1b157a81d1204e55f7112f3d9f2141550b25a903f940803a1db0264eb4cf0b5727e08066849d469ac412a9693d20326f8b22e2472', '钱小红', '13900000002', 'qian@stu.edu.cn', 'student', 1, '2026-01-22 09:15:00'),
(7, 'student3', 'scrypt:32768:8:1$DkTP76k9wZO524Yf$77ac98a366f427f04228c8f1b157a81d1204e55f7112f3d9f2141550b25a903f940803a1db0264eb4cf0b5727e08066849d469ac412a9693d20326f8b22e2472', '孙小刚', '13900000003', 'sun@stu.edu.cn', 'student', 1, '2026-01-25 10:00:00'),
(8, 'student4', 'scrypt:32768:8:1$DkTP76k9wZO524Yf$77ac98a366f427f04228c8f1b157a81d1204e55f7112f3d9f2141550b25a903f940803a1db0264eb4cf0b5727e08066849d469ac412a9693d20326f8b22e2472', '周小丽', '13900000004', 'zhou@stu.edu.cn', 'student', 1, '2026-02-03 08:45:00'),
(9, 'student5', 'scrypt:32768:8:1$DkTP76k9wZO524Yf$77ac98a366f427f04228c8f1b157a81d1204e55f7112f3d9f2141550b25a903f940803a1db0264eb4cf0b5727e08066849d469ac412a9693d20326f8b22e2472', '吴小强', '13900000005', 'wu@stu.edu.cn', 'student', 1, '2026-02-08 14:30:00'),
(10, 'student6', 'scrypt:32768:8:1$DkTP76k9wZO524Yf$77ac98a366f427f04228c8f1b157a81d1204e55f7112f3d9f2141550b25a903f940803a1db0264eb4cf0b5727e08066849d469ac412a9693d20326f8b22e2472', '郑小美', '13900000006', 'zheng@stu.edu.cn', 'student', 1, '2026-02-15 11:20:00'),
(11, 'student7', 'scrypt:32768:8:1$DkTP76k9wZO524Yf$77ac98a366f427f04228c8f1b157a81d1204e55f7112f3d9f2141550b25a903f940803a1db0264eb4cf0b5727e08066849d469ac412a9693d20326f8b22e2472', '陈小华', '13900000007', 'chen@stu.edu.cn', 'student', 1, '2026-02-20 09:00:00'),
(12, 'student8', 'scrypt:32768:8:1$DkTP76k9wZO524Yf$77ac98a366f427f04228c8f1b157a81d1204e55f7112f3d9f2141550b25a903f940803a1db0264eb4cf0b5727e08066849d469ac412a9693d20326f8b22e2472', '林小杰', '13900000008', 'lin@stu.edu.cn', 'student', 1, '2026-03-01 10:15:00'),
(13, 'student9', 'scrypt:32768:8:1$DkTP76k9wZO524Yf$77ac98a366f427f04228c8f1b157a81d1204e55f7112f3d9f2141550b25a903f940803a1db0264eb4cf0b5727e08066849d469ac412a9693d20326f8b22e2472', '黄小芳', '13900000009', 'huang@stu.edu.cn', 'student', 1, '2026-03-05 08:30:00'),
(14, 'student10', 'scrypt:32768:8:1$DkTP76k9wZO524Yf$77ac98a366f427f04228c8f1b157a81d1204e55f7112f3d9f2141550b25a903f940803a1db0264eb4cf0b5727e08066849d469ac412a9693d20326f8b22e2472', '杨小伟', '13900000010', 'yang@stu.edu.cn', 'student', 1, '2026-03-10 15:00:00'),
(15, 'student11', 'scrypt:32768:8:1$DkTP76k9wZO524Yf$77ac98a366f427f04228c8f1b157a81d1204e55f7112f3d9f2141550b25a903f940803a1db0264eb4cf0b5727e08066849d469ac412a9693d20326f8b22e2472', '刘小燕', '13900000011', 'liu@stu.edu.cn', 'student', 1, '2026-03-15 09:30:00');

-- 学生信息
INSERT INTO `student_profile` (`user_id`,`student_no`,`college`,`class_name`,`grade`,`gender`) VALUES
(5, '2022001001', '计算机科学与技术学院', '软件2201', '2022级', '男'),
(6, '2022001002', '计算机科学与技术学院', '软件2201', '2022级', '女'),
(7, '2022002001', '土木工程学院', '土木2201', '2022级', '男'),
(8, '2022002002', '建筑学院', '建筑2201', '2022级', '女'),
(9, '2023001001', '计算机科学与技术学院', '计科2301', '2023级', '男'),
(10, '2023001002', '管理工程学院', '工管2301', '2023级', '女'),
(11, '2023002001', '土木工程学院', '土木2301', '2023级', '男'),
(12, '2024001001', '计算机科学与技术学院', '软件2401', '2024级', '男'),
(13, '2024001002', '建筑学院', '建筑2401', '2024级', '女'),
(14, '2024002001', '管理工程学院', '信管2401', '2024级', '男'),
(15, '2024002002', '计算机科学与技术学院', '计科2401', '2024级', '女');

-- 咨询师信息
INSERT INTO `counselor_profile` (`user_id`,`staff_no`,`specialty`,`title`,`bio`) VALUES
(2, 'T2020001', '焦虑症,抑郁症,人际关系', '副教授', '国家二级心理咨询师，从事大学生心理健康教育工作10年，擅长认知行为治疗和情绪管理。'),
(3, 'T2020002', '学业压力,职业规划,自我认知', '讲师', '心理学硕士，持有国家心理咨询师资格证，擅长使用沙盘治疗和绘画疗法。'),
(4, 'T2021001', '情感问题,家庭关系,社交恐惧', '副教授', '从事心理咨询工作8年，擅长采用叙事心理治疗与正念疗法帮助学生。');

-- 菜单数据
INSERT INTO `menu` (`id`,`name`,`path`,`component`,`icon`,`parent_id`,`sort_order`,`visible`,`status`) VALUES
-- 学生菜单
(1, '学生首页', '/student/home', 'student/Home', 'House', 0, 1, 1, 1),
(2, '心情树洞', '', '', 'EditPen', 0, 2, 1, 1),
(3, '我的日记', '/student/diary', 'student/DiaryList', 'Notebook', 2, 1, 1, 1),
(4, '发布日记', '/student/diary/edit', 'student/DiaryEdit', 'Edit', 2, 2, 1, 1),
(5, '日记广场', '/student/diary/square', 'student/DiarySquare', 'ChatDotRound', 2, 3, 1, 1),
(6, '心理测评', '', '', 'Document', 0, 3, 1, 1),
(7, '量表列表', '/student/scale', 'student/ScaleList', 'List', 6, 1, 1, 1),
(8, '测评历史', '/student/assessment/history', 'student/AssessmentHistory', 'Timer', 6, 2, 1, 1),
(9, '情绪报告', '/student/emotion', 'student/EmotionReport', 'TrendCharts', 0, 4, 1, 1),
(10, '咨询预约', '', '', 'Service', 0, 5, 1, 1),
(11, '咨询师列表', '/student/counselor', 'student/CounselorList', 'User', 10, 1, 1, 1),
(12, '我的预约', '/student/appointment', 'student/MyAppointments', 'Calendar', 10, 2, 1, 1),
(13, '消息通知', '/student/notification', 'student/Notifications', 'Bell', 0, 6, 1, 1),
-- 咨询师菜单
(20, '咨询师首页', '/counselor/home', 'counselor/Home', 'House', 0, 1, 1, 1),
(21, '排班管理', '/counselor/schedule', 'counselor/ScheduleManage', 'Calendar', 0, 2, 1, 1),
(22, '预约管理', '/counselor/appointment', 'counselor/AppointmentManage', 'DocumentChecked', 0, 3, 1, 1),
(23, '学生档案', '/counselor/student-profile', 'counselor/StudentProfile', 'Folder', 0, 4, 1, 1),
(24, '消息通知', '/counselor/notification', 'counselor/Notifications', 'Bell', 0, 5, 1, 1),
-- 管理员菜单
(30, '数据看板', '/admin/dashboard', 'admin/Dashboard', 'DataAnalysis', 0, 1, 1, 1),
(31, '学生管理', '/admin/student', 'admin/StudentManage', 'User', 0, 2, 1, 1),
(32, '重点关注', '/admin/alert', 'admin/AlertList', 'WarningFilled', 0, 3, 1, 1),
(33, '咨询师管理', '/admin/counselor', 'admin/CounselorManage', 'Avatar', 0, 4, 1, 1),
(34, '量表管理', '/admin/scale', 'admin/ScaleManage', 'Document', 0, 5, 1, 1),
(35, '资源管理', '/admin/resource', 'admin/ResourceManage', 'FolderOpened', 0, 6, 1, 1),
(36, '预警配置', '/admin/alert-config', 'admin/AlertConfig', 'Setting', 0, 7, 1, 1),
(37, '数据统计', '/admin/data-report', 'admin/DataReport', 'PieChart', 0, 8, 1, 1),
(38, '系统管理', '', '', 'Tools', 0, 9, 1, 1),
(39, '菜单管理', '/admin/menu', 'admin/MenuManage', 'Menu', 38, 1, 0, 1),
(40, '角色管理', '/admin/role', 'admin/RoleManage', 'Lock', 38, 2, 1, 1),
(41, '通知管理', '/admin/notification', 'admin/NotificationManage', 'Message', 38, 3, 1, 1);

-- 角色数据
INSERT INTO `role` (`id`,`name`,`code`,`description`,`status`,`created_at`) VALUES
(1, '管理员', 'admin', '系统管理员，拥有最高权限', 1, '2026-01-05 09:00:00'),
(2, '咨询师', 'counselor', '心理咨询师，负责排班和预约管理', 1, '2026-01-05 09:00:00'),
(3, '学生', 'student', '学生用户，可以记录日记和测评', 1, '2026-01-05 09:00:00');

-- 角色菜单关联
INSERT INTO `role_menu` (`role_id`,`menu_id`) VALUES
-- 学生角色菜单
(3,1),(3,2),(3,3),(3,4),(3,5),(3,6),(3,7),(3,8),(3,9),(3,10),(3,11),(3,12),(3,13),
-- 咨询师角色菜单
(2,20),(2,21),(2,22),(2,23),(2,24),
-- 管理员角色菜单
(1,30),(1,31),(1,32),(1,33),(1,34),(1,35),(1,36),(1,37),(1,38),(1,39),(1,40),(1,41);

-- 心理量表
INSERT INTO `scale` (`id`,`name`,`description`,`question_count`,`estimated_time`,`status`,`created_at`) VALUES
(1, 'SCL-90 症状自评量表', 'SCL-90量表包含90个项目，涵盖躯体化、强迫症状、人际敏感、抑郁、焦虑、敌对、恐怖、偏执、精神病性等9个因子，是当前使用较为广泛的心理健康评定量表之一。', 10, 15, 1, '2026-01-10 10:00:00'),
(2, 'SDS 抑郁自评量表', 'SDS量表由Zung编制，用于评定抑郁症状的轻重程度及其在治疗中的变化。共20个项目，每次评估需10分钟左右。', 10, 10, 1, '2026-01-12 14:00:00');

-- SCL-90 示例题目(10题, 每个因子各选1题)
INSERT INTO `scale_question` (`scale_id`,`question_no`,`content`,`options`,`factor`) VALUES
(1, 1, '头痛', '[{"label":"没有","value":1},{"label":"很轻","value":2},{"label":"中等","value":3},{"label":"偏重","value":4},{"label":"严重","value":5}]', '躯体化'),
(1, 2, '反复检查已做好的事情', '[{"label":"没有","value":1},{"label":"很轻","value":2},{"label":"中等","value":3},{"label":"偏重","value":4},{"label":"严重","value":5}]', '强迫症状'),
(1, 3, '觉得别人不理解您、不同情您', '[{"label":"没有","value":1},{"label":"很轻","value":2},{"label":"中等","value":3},{"label":"偏重","value":4},{"label":"严重","value":5}]', '人际敏感'),
(1, 4, '感到苦闷', '[{"label":"没有","value":1},{"label":"很轻","value":2},{"label":"中等","value":3},{"label":"偏重","value":4},{"label":"严重","value":5}]', '抑郁'),
(1, 5, '感到紧张或容易紧张', '[{"label":"没有","value":1},{"label":"很轻","value":2},{"label":"中等","value":3},{"label":"偏重","value":4},{"label":"严重","value":5}]', '焦虑'),
(1, 6, '容易烦恼和激动', '[{"label":"没有","value":1},{"label":"很轻","value":2},{"label":"中等","value":3},{"label":"偏重","value":4},{"label":"严重","value":5}]', '敌对'),
(1, 7, '害怕空旷的场所或街道', '[{"label":"没有","value":1},{"label":"很轻","value":2},{"label":"中等","value":3},{"label":"偏重","value":4},{"label":"严重","value":5}]', '恐怖'),
(1, 8, '觉得别人在注视您或谈论您', '[{"label":"没有","value":1},{"label":"很轻","value":2},{"label":"中等","value":3},{"label":"偏重","value":4},{"label":"严重","value":5}]', '偏执'),
(1, 9, '您的脑子里出现不属于您的思维', '[{"label":"没有","value":1},{"label":"很轻","value":2},{"label":"中等","value":3},{"label":"偏重","value":4},{"label":"严重","value":5}]', '精神病性'),
(1, 10, '对事物不感兴趣', '[{"label":"没有","value":1},{"label":"很轻","value":2},{"label":"中等","value":3},{"label":"偏重","value":4},{"label":"严重","value":5}]', '其他');

-- SDS 示例题目(10题)
INSERT INTO `scale_question` (`scale_id`,`question_no`,`content`,`options`,`factor`) VALUES
(2, 1, '我觉得闷闷不乐、情绪低沉', '[{"label":"没有或很少时间","value":1},{"label":"少部分时间","value":2},{"label":"相当多时间","value":3},{"label":"绝大部分时间","value":4}]', '抑郁情绪'),
(2, 2, '我觉得一天之中早晨最好', '[{"label":"没有或很少时间","value":4},{"label":"少部分时间","value":3},{"label":"相当多时间","value":2},{"label":"绝大部分时间","value":1}]', '抑郁情绪'),
(2, 3, '我一阵阵哭出来或觉得想哭', '[{"label":"没有或很少时间","value":1},{"label":"少部分时间","value":2},{"label":"相当多时间","value":3},{"label":"绝大部分时间","value":4}]', '抑郁情绪'),
(2, 4, '我晚上睡眠不好', '[{"label":"没有或很少时间","value":1},{"label":"少部分时间","value":2},{"label":"相当多时间","value":3},{"label":"绝大部分时间","value":4}]', '生理障碍'),
(2, 5, '我吃的跟平常一样多', '[{"label":"没有或很少时间","value":4},{"label":"少部分时间","value":3},{"label":"相当多时间","value":2},{"label":"绝大部分时间","value":1}]', '生理障碍'),
(2, 6, '我觉得做任何事情都很困难', '[{"label":"没有或很少时间","value":1},{"label":"少部分时间","value":2},{"label":"相当多时间","value":3},{"label":"绝大部分时间","value":4}]', '精神运动'),
(2, 7, '我觉得将来没有什么希望', '[{"label":"没有或很少时间","value":1},{"label":"少部分时间","value":2},{"label":"相当多时间","value":3},{"label":"绝大部分时间","value":4}]', '心理障碍'),
(2, 8, '我觉得比平常容易生气', '[{"label":"没有或很少时间","value":1},{"label":"少部分时间","value":2},{"label":"相当多时间","value":3},{"label":"绝大部分时间","value":4}]', '心理障碍'),
(2, 9, '我觉得我的生活相当好', '[{"label":"没有或很少时间","value":4},{"label":"少部分时间","value":3},{"label":"相当多时间","value":2},{"label":"绝大部分时间","value":1}]', '心理障碍'),
(2, 10, '我觉得我是有用的和不可缺少的人', '[{"label":"没有或很少时间","value":4},{"label":"少部分时间","value":3},{"label":"相当多时间","value":2},{"label":"绝大部分时间","value":1}]', '心理障碍');

-- 测评记录
INSERT INTO `assessment` (`user_id`,`scale_id`,`answers`,`total_score`,`factor_scores`,`report`,`created_at`) VALUES
(5, 1, '{"1":2,"2":3,"3":2,"4":3,"5":2,"6":2,"7":1,"8":2,"9":1,"10":2}', 20.00, '{"躯体化":2,"强迫症状":3,"人际敏感":2,"抑郁":3,"焦虑":2,"敌对":2,"恐怖":1,"偏执":2,"精神病性":1,"其他":2}', '评估等级: 轻度\n您存在轻度心理困扰，建议关注自身情绪变化，适当放松。', '2026-02-10 14:30:00'),
(5, 2, '{"1":2,"2":3,"3":1,"4":2,"5":3,"6":2,"7":1,"8":2,"9":3,"10":3}', 22.00, '{"抑郁情绪":2,"生理障碍":2.5,"精神运动":2,"心理障碍":2.25}', '评估等级: 正常\n您尚无抑郁倾向，请继续保持良好心态。', '2026-03-05 10:00:00'),
(6, 1, '{"1":3,"2":4,"3":3,"4":4,"5":3,"6":3,"7":2,"8":3,"9":2,"10":3}', 30.00, '{"躯体化":3,"强迫症状":4,"人际敏感":3,"抑郁":4,"焦虑":3,"敌对":3,"恐怖":2,"偏执":3,"精神病性":2,"其他":3}', '评估等级: 中度\n您存在中度心理问题，建议寻求专业心理咨询帮助。', '2026-02-15 09:20:00'),
(7, 1, '{"1":1,"2":1,"3":2,"4":1,"5":2,"6":1,"7":1,"8":1,"9":1,"10":1}', 12.00, '{"躯体化":1,"强迫症状":1,"人际敏感":2,"抑郁":1,"焦虑":2,"敌对":1,"恐怖":1,"偏执":1,"精神病性":1,"其他":1}', '评估等级: 正常\n您的心理健康状况良好，请继续保持。', '2026-02-20 16:00:00'),
(8, 2, '{"1":3,"2":2,"3":3,"4":3,"5":2,"6":3,"7":3,"8":3,"9":2,"10":2}', 26.00, '{"抑郁情绪":2.67,"生理障碍":2.5,"精神运动":3,"心理障碍":2.5}', '评估等级: 轻度抑郁\n您存在轻度抑郁倾向，建议多与朋友交流，保持规律作息。', '2026-03-01 11:00:00'),
(9, 1, '{"1":2,"2":2,"3":3,"4":2,"5":3,"6":2,"7":1,"8":2,"9":1,"10":2}', 20.00, '{"躯体化":2,"强迫症状":2,"人际敏感":3,"抑郁":2,"焦虑":3,"敌对":2,"恐怖":1,"偏执":2,"精神病性":1,"其他":2}', '评估等级: 轻度\n您存在轻度心理困扰，建议关注自身情绪变化，适当放松。', '2026-03-10 15:30:00'),
(10, 2, '{"1":1,"2":3,"3":1,"4":1,"5":3,"6":1,"7":1,"8":1,"9":3,"10":4}', 19.00, '{"抑郁情绪":1.67,"生理障碍":2,"精神运动":1,"心理障碍":2.25}', '评估等级: 正常\n您尚无抑郁倾向，请继续保持良好心态。', '2026-03-15 09:00:00'),
(11, 1, '{"1":4,"2":3,"3":4,"4":4,"5":4,"6":3,"7":3,"8":4,"9":3,"10":4}', 36.00, '{"躯体化":4,"强迫症状":3,"人际敏感":4,"抑郁":4,"焦虑":4,"敌对":3,"恐怖":3,"偏执":4,"精神病性":3,"其他":4}', '评估等级: 重度\n您存在较严重的心理问题，强烈建议尽快预约心理咨询师。', '2026-03-20 10:00:00'),
(12, 2, '{"1":2,"2":3,"3":2,"4":2,"5":3,"6":1,"7":1,"8":2,"9":3,"10":3}', 22.00, '{"抑郁情绪":2.33,"生理障碍":2.5,"精神运动":1,"心理障碍":2.25}', '评估等级: 正常\n您尚无抑郁倾向，请继续保持良好心态。', '2026-04-01 14:00:00'),
(13, 1, '{"1":2,"2":2,"3":2,"4":3,"5":2,"6":2,"7":1,"8":2,"9":2,"10":2}', 20.00, '{"躯体化":2,"强迫症状":2,"人际敏感":2,"抑郁":3,"焦虑":2,"敌对":2,"恐怖":1,"偏执":2,"精神病性":2,"其他":2}', '评估等级: 轻度\n您存在轻度心理困扰，建议关注自身情绪变化，适当放松。', '2026-04-05 11:30:00');

-- 心情日记
INSERT INTO `diary` (`id`,`user_id`,`content`,`images`,`mood_tag`,`privacy`,`likes`,`created_at`) VALUES
(1, 5, '今天的数据结构课讲了红黑树，感觉好难啊，脑子要炸了。不过课后和同学讨论了一下，好像又能理解一点了。', '[]', '焦虑', 'public', 3, '2026-02-05 20:30:00'),
(2, 5, '周末去图书馆自习了一整天，效率还挺高的。看了好几章操作系统的书，心情不错！', '[]', '开心', 'public', 5, '2026-02-08 21:00:00'),
(3, 6, '宿舍里和室友闹了点小矛盾，感觉很郁闷。不知道该怎么处理人际关系。', '[]', '难过', 'private', 0, '2026-02-10 22:15:00'),
(4, 6, '今天去做了学校的心理测评，结果有点不太好。决定要更加注意自己的心理状态了。', '[]', '平静', 'public', 2, '2026-02-15 19:00:00'),
(5, 7, '打了一下午篮球，出了一身汗！运动真的是最好的解压方式，推荐大家多运动。', '[]', '开心', 'public', 8, '2026-02-12 18:30:00'),
(6, 8, '期中考试快到了，每天都在复习，感觉压力好大。希望能考个好成绩。', '[]', '焦虑', 'private', 0, '2026-02-25 23:00:00'),
(7, 8, '考试终于结束了！虽然有道题不太确定，但整体感觉还行。可以好好休息一下了。', '[]', '开心', 'public', 4, '2026-03-02 17:00:00'),
(8, 9, '最近一直在失眠，脑子里全是各种乱七八糟的想法。不知道是不是太焦虑了。', '[]', '焦虑', 'private', 0, '2026-03-05 01:30:00'),
(9, 9, '今天和心理老师聊了一下，感觉好多了。老师教了我一些放松的方法，回去试试。', '[]', '平静', 'public', 6, '2026-03-08 16:00:00'),
(10, 10, '春天来了，校园里的樱花开了！今天和朋友去拍了好多照片，心情超好～', '[]', '开心', 'public', 10, '2026-03-15 15:30:00'),
(11, 11, '又是孤独的一天。觉得什么都没意思，不想上课也不想社交。', '[]', '难过', 'private', 0, '2026-03-18 22:00:00'),
(12, 11, '强迫自己去跑了步，跑完之后好像没那么丧了。运动果然有效。', '[]', '平静', 'public', 3, '2026-03-20 20:00:00'),
(13, 12, '今天的编程实验做得很顺利，第一个完成的！教授还表扬了我，超开心。', '[]', '开心', 'public', 7, '2026-03-22 17:30:00'),
(14, 13, '下雨天窝在宿舍看了一本关于正念冥想的书，挺有收获的。推荐《当下的力量》。', '[]', '平静', 'public', 5, '2026-03-25 14:00:00'),
(15, 14, '和爸妈视频聊天了一个多小时，说了说最近的烦恼。家人的支持真的很重要。', '[]', '开心', 'public', 6, '2026-03-28 21:00:00'),
(16, 5, '最近觉得学习没方向，不知道以后要做什么。有点迷茫。', '[]', '难过', 'private', 0, '2026-03-30 23:30:00'),
(17, 5, '去参加了一个创业分享会，听了几位学长学姐的经历，感觉又有了动力！', '[]', '开心', 'public', 4, '2026-04-02 19:00:00'),
(18, 6, '今天天气特别好，和闺蜜去校园散步了。把之前的不愉快都说开了，感觉轻松多了。', '[]', '开心', 'public', 8, '2026-04-04 16:30:00'),
(19, 7, '考研还是考公？好纠结，感觉两个选择都有利有弊。', '[]', '焦虑', 'private', 0, '2026-04-06 22:00:00'),
(20, 8, '参加了学校心理健康月的活动，画了一幅画，主题是"我心中的大海"。很治愈。', '[]', '平静', 'public', 5, '2026-04-08 15:00:00'),
(21, 9, '这几天情绪又不太好了，总是莫名其妙地想哭。可能还是要去找老师聊聊。', '[]', '难过', 'private', 0, '2026-04-09 23:00:00'),
(22, 10, '和辅导员聊了一下就业的事情，分析了一下自己的优势，心里有谱多了。', '[]', '开心', 'public', 3, '2026-04-10 10:00:00'),
(23, 11, '持续低落了快一周了，决定预约心理咨询。不能再这样下去了。', '[]', '难过', 'private', 0, '2026-04-10 21:00:00'),
(24, 12, '今天学了Docker，感觉技术世界真的很广阔，学无止境！', '[]', '开心', 'public', 4, '2026-04-11 18:00:00'),
(25, 15, '第一次写树洞。最近课程好多，每天晚上都要十二点才能睡。', '[]', '焦虑', 'public', 2, '2026-04-11 23:30:00');

-- 情感分析结果
INSERT INTO `sentiment_result` (`diary_id`,`score`,`emotion_type`,`keywords`,`analyzed_at`) VALUES
(1, 0.3200, 'negative', '数据结构,红黑树,难,讨论,理解', '2026-02-05 20:30:00'),
(2, 0.8500, 'positive', '图书馆,自习,效率,操作系统,心情', '2026-02-08 21:00:00'),
(3, 0.1800, 'negative', '室友,矛盾,郁闷,人际关系', '2026-02-10 22:15:00'),
(4, 0.4500, 'neutral', '心理测评,注意,心理状态', '2026-02-15 19:00:00'),
(5, 0.9200, 'positive', '篮球,运动,解压,推荐', '2026-02-12 18:30:00'),
(6, 0.2500, 'negative', '考试,复习,压力,成绩', '2026-02-25 23:00:00'),
(7, 0.7800, 'positive', '考试结束,休息,感觉还行', '2026-03-02 17:00:00'),
(8, 0.1500, 'negative', '失眠,焦虑,乱七八糟', '2026-03-05 01:30:00'),
(9, 0.6800, 'positive', '心理老师,放松,方法', '2026-03-08 16:00:00'),
(10, 0.9500, 'positive', '春天,樱花,朋友,照片,心情', '2026-03-15 15:30:00'),
(11, 0.1000, 'negative', '孤独,没意思,不想', '2026-03-18 22:00:00'),
(12, 0.5500, 'neutral', '跑步,运动,有效', '2026-03-20 20:00:00'),
(13, 0.9000, 'positive', '编程,实验,表扬,开心', '2026-03-22 17:30:00'),
(14, 0.7000, 'positive', '正念冥想,收获,推荐', '2026-03-25 14:00:00'),
(15, 0.8200, 'positive', '爸妈,视频,支持,家人', '2026-03-28 21:00:00'),
(16, 0.2000, 'negative', '学习,方向,迷茫', '2026-03-30 23:30:00'),
(17, 0.8000, 'positive', '创业,分享,动力,学长学姐', '2026-04-02 19:00:00'),
(18, 0.8800, 'positive', '天气,闺蜜,散步,轻松', '2026-04-04 16:30:00'),
(19, 0.3000, 'negative', '考研,考公,纠结', '2026-04-06 22:00:00'),
(20, 0.7200, 'positive', '心理健康,活动,画画,治愈', '2026-04-08 15:00:00'),
(21, 0.1200, 'negative', '情绪,想哭,老师', '2026-04-09 23:00:00'),
(22, 0.7500, 'positive', '辅导员,就业,优势', '2026-04-10 10:00:00'),
(23, 0.0800, 'negative', '低落,心理咨询,预约', '2026-04-10 21:00:00'),
(24, 0.8700, 'positive', 'Docker,技术,学无止境', '2026-04-11 18:00:00'),
(25, 0.3500, 'negative', '课程,晚上,十二点', '2026-04-11 23:30:00');

-- 推荐资源
INSERT INTO `resource` (`title`,`type`,`content`,`category`,`tags`,`status`,`created_at`) VALUES
('如何与焦虑和平相处', 'article', '焦虑是一种正常的情绪反应，适度的焦虑可以帮助我们更好地应对挑战。以下是一些有效的焦虑管理方法：\n\n1. 深呼吸练习：每天花5分钟进行腹式呼吸\n2. 规律运动：每周3次以上30分钟的有氧运动\n3. 正念冥想：学习活在当下\n4. 合理安排时间：制定可行的计划\n5. 寻求支持：和信任的人倾诉', '治愈', '焦虑,情绪管理,自我调节', 1, '2026-01-20 10:00:00'),
('给自己一个拥抱——大学生抑郁情绪应对', 'article', '当你感到抑郁和低落时，请记住这不是你的错。以下是一些实用的建议：\n\n1. 承认自己的感受，不要压抑\n2. 保持基本的作息规律\n3. 找一个安全的人倾诉\n4. 做一些简单的体力活动\n5. 如果症状持续，请务必寻求专业帮助', '治愈', '抑郁,情绪低落,心理健康', 1, '2026-01-25 14:00:00'),
('478呼吸放松法', 'article', '478呼吸法是一种简单有效的放松技巧：\n\n1. 用鼻子吸气4秒\n2. 屏住呼吸7秒\n3. 用嘴巴缓慢呼气8秒\n4. 重复3-4次\n\n这个方法可以帮助快速缓解焦虑，建议每天练习两次。', '放松', '呼吸,放松,冥想', 1, '2026-02-01 09:00:00'),
('雨后森林-30分钟白噪音', 'music', '一段30分钟的自然白噪音，包含雨声、鸟鸣和溪流声，适合学习、冥想和入睡时播放。', '舒缓', '白噪音,睡眠,放松', 1, '2026-02-05 11:00:00'),
('冥想入门-正念呼吸引导', 'music', '适合初学者的10分钟正念呼吸引导音频，帮助你学会觉察自己的身体感受和思绪。', '舒缓', '冥想,正念,引导', 1, '2026-02-10 15:00:00'),
('大学生人际关系指南', 'article', '大学是锻炼人际交往能力的重要阶段。这篇文章将帮助你：\n\n1. 了解常见的人际困扰\n2. 学习有效沟通技巧\n3. 建立健康的社交边界\n4. 处理宿舍矛盾\n5. 培养深度友谊', '成长', '人际关系,社交,沟通', 1, '2026-02-15 10:00:00'),
('认识压力——压力管理小课堂', 'article', '适度的压力是前进的动力，但过度的压力会影响身心健康。学会识别压力信号，掌握科学的压力管理方法。', '知识', '压力,管理,心理科普', 1, '2026-02-20 09:30:00'),
('夜晚钢琴曲集-助眠音乐', 'music', '精选10首经典钢琴曲，轻柔舒缓，帮助你放松身心，安然入睡。', '舒缓', '钢琴,助眠,放松', 1, '2026-03-01 16:00:00'),
('自我成长读书清单', 'article', '推荐10本有助于心理成长的好书：《被讨厌的勇气》《自卑与超越》《当下的力量》《少有人走的路》等。', '成长', '读书,成长,心理学', 1, '2026-03-05 11:00:00'),
('如何应对考试焦虑', 'article', '考试焦虑是大学生常见的心理问题。本文从认知、行为和身体三个层面，提供系统的应对策略。', '治愈', '考试,焦虑,学业', 1, '2026-03-10 14:00:00'),
('渐进式肌肉放松训练', 'tip', '从脚趾开始，逐步收紧再放松身体各部位的肌肉。每个部位保持紧张5秒，然后放松15秒。整个过程约需15分钟。', '放松', '放松,肌肉,训练', 1, '2026-03-15 10:00:00'),
('情绪日记：记录的力量', 'article', '坚持写情绪日记可以帮助你更好地了解自己的情绪模式，发现情绪触发点，从而进行有效的自我调节。', '心理科普', '日记,情绪,自我觉察', 1, '2026-03-20 09:00:00'),
('森林漫步-大自然声音合集', 'music', '60分钟大自然声音合集，包含森林、溪流、鸟鸣等声音，适合放松和专注时听。', '舒缓', '自然,声音,放松', 1, '2026-04-01 15:00:00'),
('大学生常见心理问题FAQ', 'article', '汇总了大学生最常见的10个心理问题及专业解答，包括学业焦虑、人际困扰、自我认同等。', '心理科普', '常见问题,解答,科普', 1, '2026-04-05 10:00:00'),
('每日正能量小贴士', 'tip', '今天的你已经很棒了！记住：完成比完美更重要。每天进步一点点，就是最好的自己。', '治愈', '正能量,鼓励,日常', 1, '2026-04-10 08:00:00');

-- 咨询师排班
INSERT INTO `schedule` (`counselor_id`,`weekday`,`start_time`,`end_time`,`max_capacity`) VALUES
(2, 1, '09:00', '11:30', 3),
(2, 3, '14:00', '16:30', 3),
(2, 5, '09:00', '11:30', 3),
(3, 2, '09:00', '11:30', 2),
(3, 4, '14:00', '17:00', 2),
(4, 1, '14:00', '16:30', 3),
(4, 3, '09:00', '11:30', 3),
(4, 5, '14:00', '16:30', 3);

-- 预约记录
INSERT INTO `appointment` (`student_id`,`counselor_id`,`schedule_date`,`schedule_time`,`reason`,`status`,`feedback`,`rating`,`created_at`) VALUES
(5, 2, '2026-02-16', '09:00-11:30', '学业压力较大，想聊聊', 'completed', '老师很专业，给了我很多建议', 5, '2026-02-12 10:00:00'),
(6, 3, '2026-02-18', '09:00-11:30', '和室友关系处不好', 'completed', '学会了很多沟通技巧', 4, '2026-02-14 15:00:00'),
(8, 2, '2026-03-09', '14:00-16:30', '考试焦虑', 'completed', NULL, NULL, '2026-03-05 09:00:00'),
(9, 4, '2026-03-10', '09:00-11:30', '失眠和焦虑', 'completed', '老师教了我放松方法，很有效', 5, '2026-03-06 14:00:00'),
(11, 2, '2026-03-23', '09:00-11:30', '感觉很孤独，情绪低落', 'completed', '预约了后续咨询', 4, '2026-03-19 10:00:00'),
(5, 3, '2026-04-08', '14:00-17:00', '职业规划迷茫', 'confirmed', NULL, NULL, '2026-04-03 11:00:00'),
(11, 4, '2026-04-14', '14:00-16:30', '持续情绪低落，需要帮助', 'pending', NULL, NULL, '2026-04-10 21:30:00'),
(9, 2, '2026-04-14', '09:00-11:30', '复查上次咨询效果', 'pending', NULL, NULL, '2026-04-09 16:00:00'),
(7, 3, '2026-04-15', '09:00-11:30', '考研vs考公选择困扰', 'pending', NULL, NULL, '2026-04-10 20:00:00'),
(15, 4, '2026-04-16', '09:00-11:30', '课程压力大想倾诉', 'confirmed', NULL, NULL, '2026-04-11 09:00:00');

-- 通知消息
INSERT INTO `notification` (`user_id`,`title`,`content`,`type`,`is_read`,`created_at`) VALUES
(5, '预约已确认', '您 2026-02-16 09:00-11:30 的心理咨询预约已被确认', 'appointment', 1, '2026-02-13 10:00:00'),
(6, '预约已确认', '您 2026-02-18 09:00-11:30 的心理咨询预约已被确认', 'appointment', 1, '2026-02-15 11:00:00'),
(5, '系统通知', '欢迎使用大学生心理健康助手系统！您可以记录心情日记、完成心理测评。', 'system', 1, '2026-01-20 08:30:00'),
(6, '系统通知', '欢迎使用大学生心理健康助手系统！您可以记录心情日记、完成心理测评。', 'system', 1, '2026-01-22 09:15:00'),
(2, '新预约申请', '赵小明 申请了 2026-04-08 14:00-17:00 的心理咨询预约', 'appointment', 0, '2026-04-03 11:00:00'),
(4, '新预约申请', '陈小华 申请了 2026-04-14 14:00-16:30 的心理咨询预约', 'appointment', 0, '2026-04-10 21:30:00'),
(2, '新预约申请', '吴小强 申请了 2026-04-14 09:00-11:30 的心理咨询预约', 'appointment', 0, '2026-04-09 16:00:00'),
(5, '预约已确认', '您 2026-04-08 14:00-17:00 的心理咨询预约已被确认', 'appointment', 0, '2026-04-04 09:00:00'),
(15, '预约已确认', '您 2026-04-16 09:00-11:30 的心理咨询预约已被确认', 'appointment', 0, '2026-04-11 10:00:00'),
(9, '情绪关怀提醒', '我们注意到您最近情绪状态不太理想，建议尝试阅读一些舒缓文章或预约心理咨询。', 'alert', 0, '2026-04-10 08:00:00'),
(11, '情绪关怀提醒', '我们注意到您最近情绪状态不太理想，如需帮助请随时预约心理咨询。', 'alert', 0, '2026-04-11 08:00:00'),
(1, '系统提醒', '本周有3条新增预警记录待处理', 'system', 0, '2026-04-11 09:00:00');

-- 预警记录
INSERT INTO `alert` (`student_id`,`alert_type`,`alert_level`,`reason`,`status`,`handled_by`,`handle_note`,`created_at`) VALUES
(6, 'assessment', 'important', 'SCL-90测评总分30分，因子平均分3.0，达到中度水平', 'resolved', 1, '已与学生面谈，建议定期咨询', '2026-02-16 10:00:00'),
(11, 'emotion', 'urgent', '近期日记情绪评分连续偏低（均值0.10），疑似存在严重情绪困扰', 'active', NULL, NULL, '2026-03-19 08:00:00'),
(11, 'assessment', 'urgent', 'SCL-90测评总分36分，多项因子达到重度水平', 'active', NULL, NULL, '2026-03-21 08:00:00'),
(9, 'emotion', 'important', '近期情绪评分出现波动，有多次消极情绪记录', 'active', NULL, NULL, '2026-04-10 08:00:00'),
(8, 'assessment', 'normal', 'SDS抑郁自评量表显示轻度抑郁倾向', 'resolved', 1, '已通知辅导员关注', '2026-03-02 10:00:00'),
(5, 'emotion', 'normal', '近期出现焦虑和迷茫情绪，日记情绪评分略低', 'dismissed', 1, '学生情绪已恢复', '2026-04-01 09:00:00'),
(13, 'emotion', 'urgent', '持续一周情绪低落，多条私密日记情绪分值极低', 'active', NULL, NULL, '2026-04-11 08:00:00');

-- 预警配置
INSERT INTO `alert_config` (`name`,`config_key`,`config_value`,`description`,`level`,`enabled`) VALUES
('情绪评分预警', 'emotion_threshold', '0.3', '情绪评分低于此值触发预警', '中', 1),
('连续低分天数', 'emotion_days', '3', '连续低分天数触发预警', '中', 1),
('SCL-90因子超标', 'scl90_threshold', '3.0', 'SCL-90因子平均分超过此值触发预警', '高', 1),
('SDS指数超标', 'sds_threshold', '53', 'SDS标准分超过此值触发预警', '高', 1),
('长期不活跃预警', 'inactive_days', '14', '超过此天数未活跃触发预警', '低', 1);

-- 日记点赞
INSERT INTO `diary_like` (`diary_id`,`user_id`,`created_at`) VALUES
(1,6,'2026-02-06 08:00:00'),(1,7,'2026-02-06 12:00:00'),(1,8,'2026-02-07 09:00:00'),
(2,6,'2026-02-09 10:00:00'),(2,7,'2026-02-09 11:00:00'),(2,8,'2026-02-09 14:00:00'),(2,9,'2026-02-10 08:00:00'),(2,10,'2026-02-10 15:00:00'),
(5,5,'2026-02-13 08:00:00'),(5,6,'2026-02-13 09:00:00'),(5,8,'2026-02-13 10:00:00'),(5,9,'2026-02-13 11:00:00'),(5,10,'2026-02-14 08:00:00'),(5,11,'2026-02-14 10:00:00'),(5,12,'2026-02-14 15:00:00'),(5,13,'2026-02-15 09:00:00'),
(10,5,'2026-03-16 08:00:00'),(10,6,'2026-03-16 09:00:00'),(10,7,'2026-03-16 10:00:00'),(10,8,'2026-03-16 14:00:00'),(10,9,'2026-03-16 15:00:00'),(10,11,'2026-03-17 08:00:00'),(10,12,'2026-03-17 10:00:00'),(10,13,'2026-03-17 11:00:00'),(10,14,'2026-03-18 08:00:00'),(10,15,'2026-03-18 10:00:00'),
(13,5,'2026-03-23 08:00:00'),(13,6,'2026-03-23 09:00:00'),(13,9,'2026-03-23 10:00:00'),(13,10,'2026-03-23 14:00:00'),(13,11,'2026-03-24 08:00:00'),(13,14,'2026-03-24 10:00:00'),(13,15,'2026-03-24 11:00:00');

-- 日记评论
INSERT INTO `diary_comment` (`diary_id`,`user_id`,`content`,`created_at`) VALUES
(1, 6, '加油！我也觉得红黑树好难😂', '2026-02-06 08:30:00'),
(1, 7, '数据结构确实不简单，一起加油！', '2026-02-06 12:30:00'),
(2, 8, '好羡慕你的自律！', '2026-02-09 14:30:00'),
(5, 6, '运动确实是最好的解压方式👍', '2026-02-13 09:30:00'),
(5, 9, '打篮球太解压了！下次一起啊', '2026-02-13 11:30:00'),
(9, 5, '心理老师真的很有帮助，我也去聊过', '2026-03-09 08:00:00'),
(10, 12, '好美！最喜欢春天的校园了', '2026-03-16 09:00:00'),
(10, 13, '照片在哪可以看到呀～', '2026-03-16 10:30:00'),
(13, 5, '太厉害了！膜拜大佬', '2026-03-23 08:30:00'),
(14, 8, '《当下的力量》真的很棒，推荐！', '2026-03-26 09:00:00'),
(15, 6, '家人的支持真的很重要❤️', '2026-03-29 08:00:00'),
(17, 7, '创业分享会在哪里举办的？下次想去', '2026-04-03 09:00:00'),
(24, 5, 'Docker真好用，我也在学！', '2026-04-12 08:00:00');

-- =====================================================
-- 补充丰富测试数据：让学生首页图表和统计更充实
-- =====================================================

-- 为 student1(赵小明=5) 补充近30天密集日记（ID 26-45）
INSERT INTO `diary` (`id`,`user_id`,`title`,`content`,`images`,`mood_tag`,`privacy`,`likes`,`created_at`) VALUES
(26, 5, '人工智能课太有趣了', '今天上了一节很有意思的人工智能课，深度学习的原理太神奇了！', '[]', '开心', 'public', 3, '2026-03-16 20:00:00'),
(27, 5, '火锅之夜', '和室友一起去吃了火锅，聊了很多有趣的事情，笑到肚子疼。', '[]', '开心', 'public', 6, '2026-03-18 21:30:00'),
(28, 5, '开题报告被打回', '论文开题报告被导师打回来了，要重新写。感觉有点受挫。', '[]', '难过', 'private', 0, '2026-03-20 22:00:00'),
(29, 5, '开题报告修改完成', '重新修改了开题报告，这次查了很多文献，应该没问题了。', '[]', '平静', 'public', 2, '2026-03-22 19:00:00'),
(30, 5, '周末跑步记录', '周末去公园跑了五公里，虽然累但感觉很爽！呼吸到了新鲜空气。', '[]', '开心', 'public', 5, '2026-03-23 17:00:00'),
(31, 5, '数据库考试考砸了', '数据库考试考砸了，估计只能勉强及格。好郁闷。', '[]', '难过', 'private', 0, '2026-03-25 20:30:00'),
(32, 5, '和朋友深聊', '和好朋友深聊了一次，说出了最近的压力，感觉被理解了。', '[]', '感恩', 'private', 0, '2026-03-27 23:00:00'),
(33, 5, '平静的一天', '今天心情还行，上午泡图书馆看了会儿闲书，下午打了会球。', '[]', '平静', 'public', 3, '2026-03-29 18:00:00'),
(34, 5, '项目Demo搞定了', '做了一个特别酷的课程项目demo，用Vue写的前端搞定了！', '[]', '开心', 'public', 8, '2026-04-01 20:00:00'),
(35, 5, '论文依然头疼', '又被论文搞得头疼，改了三遍还是达不到导师的要求。', '[]', '焦虑', 'private', 0, '2026-04-03 22:30:00'),
(36, 5, '心理健康讲座', '参加了校园心理健康周的讲座，学到了很多情绪管理的方法。', '[]', '平静', 'public', 4, '2026-04-04 16:00:00'),
(37, 5, '考完最后一门', '今天考完了最后一门课，感觉如释重负！终于可以喘口气了。', '[]', '开心', 'public', 7, '2026-04-05 17:30:00'),
(38, 5, '空虚的一天', '一个人在宿舍待了一天，什么也不想做。有点空虚。', '[]', '难过', 'private', 0, '2026-04-06 21:00:00'),
(39, 5, '骑车赏花', '今天天气特别好，骑自行车绕了校园一圈，看到了好多花开了。', '[]', '开心', 'public', 5, '2026-04-07 18:00:00'),
(40, 5, '编程比赛参赛记', '和同学组队参加了编程比赛，虽然没有获奖但过程很开心。', '[]', '开心', 'public', 6, '2026-04-08 20:00:00'),
(41, 5, '失眠夜', '晚上失眠了，脑子里一直在想各种事情。明天还有早课。', '[]', '焦虑', 'private', 0, '2026-04-09 01:00:00'),
(42, 5, '咨询师聊天收获', '和心理咨询师聊了一次，老师帮我分析了焦虑的来源，感觉清晰多了。', '[]', '平静', 'public', 3, '2026-04-10 16:00:00'),
(43, 5, '论文突破瓶颈', '今天效率很高，一口气写了两千字论文，感觉突破了瓶颈！', '[]', '开心', 'public', 4, '2026-04-11 19:00:00'),
(44, 5, '正念冥想初体验', '下午去做了一次正念冥想练习，15分钟就感觉整个人平静下来了。', '[]', '平静', 'public', 3, '2026-04-12 17:00:00'),
(45, 5, '期待明天的爬山', '周末计划和朋友去爬山，期待明天的户外活动！最近状态恢复了不少。', '[]', '开心', 'public', 5, '2026-04-13 10:00:00');

-- 为 student2(钱小红=6) 补充近期日记（ID 46-55）
INSERT INTO `diary` (`id`,`user_id`,`title`,`content`,`images`,`mood_tag`,`privacy`,`likes`,`created_at`) VALUES
(46, 6, '考研复习日记', '准备考研了，每天泡图书馆到闭馆。虽然辛苦但觉得很充实。', '[]', '平静', 'public', 4, '2026-03-20 22:00:00'),
(47, 6, '模考进步了', '今天模考成绩出来了，比上次进步了不少！', '[]', '开心', 'public', 6, '2026-03-28 18:00:00'),
(48, 6, '室友关系修复', '和室友的关系慢慢好起来了，学会了主动沟通。', '[]', '开心', 'public', 5, '2026-04-02 20:00:00'),
(49, 6, '背单词崩溃记', '背单词背到崩溃，感觉自己是金鱼的记忆。', '[]', '焦虑', 'private', 0, '2026-04-06 23:00:00'),
(50, 6, '新方法好用', '收到了学长推荐的学习方法，今天试了试艾宾浩斯记忆法，好像有效！', '[]', '开心', 'public', 3, '2026-04-09 19:00:00'),
(51, 6, '看电影放松', '周末给自己放了半天假，去看了一场电影，心情超好！', '[]', '开心', 'public', 7, '2026-04-12 16:00:00'),
(52, 6, '搞懂高数定理', '今天复习了一整天高数，终于把那个定理证明搞懂了。', '[]', '平静', 'public', 2, '2026-04-13 21:00:00'),
(53, 7, '决定考研', '终于决定考研了！给自己定了一个详细的复习计划。', '[]', '开心', 'public', 5, '2026-04-08 19:00:00'),
(54, 7, '和导师讨论', '和导师聊了聊研究方向，对未来更有信心了。', '[]', '开心', 'public', 3, '2026-04-11 17:00:00'),
(55, 8, '坚持早起跑步', '最近状态好了很多，每天坚持早起跑步，感觉整个人都精神了。', '[]', '开心', 'public', 6, '2026-04-13 08:00:00');

-- 补充情感分析结果
INSERT INTO `sentiment_result` (`diary_id`,`score`,`emotion_type`,`keywords`,`analyzed_at`) VALUES
(26, 0.8800, 'positive', '人工智能,深度学习,神奇,有意思', '2026-03-16 20:00:00'),
(27, 0.9100, 'positive', '火锅,室友,有趣,笑', '2026-03-18 21:30:00'),
(28, 0.2200, 'negative', '论文,打回,重写,受挫', '2026-03-20 22:00:00'),
(29, 0.5800, 'neutral', '修改,开题报告,文献', '2026-03-22 19:00:00'),
(30, 0.8500, 'positive', '公园,跑步,新鲜空气,爽', '2026-03-23 17:00:00'),
(31, 0.1800, 'negative', '考试,考砸,及格,郁闷', '2026-03-25 20:30:00'),
(32, 0.7200, 'positive', '深聊,压力,理解,朋友', '2026-03-27 23:00:00'),
(33, 0.6000, 'neutral', '图书馆,闲书,打球', '2026-03-29 18:00:00'),
(34, 0.9200, 'positive', '项目,demo,Vue,前端', '2026-04-01 20:00:00'),
(35, 0.2500, 'negative', '论文,头疼,导师,要求', '2026-04-03 22:30:00'),
(36, 0.6500, 'positive', '心理健康,讲座,情绪管理', '2026-04-04 16:00:00'),
(37, 0.8800, 'positive', '考完,如释重负,喘气', '2026-04-05 17:30:00'),
(38, 0.2000, 'negative', '宿舍,不想做,空虚', '2026-04-06 21:00:00'),
(39, 0.8600, 'positive', '天气,自行车,校园,花', '2026-04-07 18:00:00'),
(40, 0.8000, 'positive', '编程比赛,组队,开心', '2026-04-08 20:00:00'),
(41, 0.2800, 'negative', '失眠,焦虑,早课', '2026-04-09 01:00:00'),
(42, 0.6800, 'positive', '咨询师,焦虑来源,清晰', '2026-04-10 16:00:00'),
(43, 0.8500, 'positive', '效率,论文,突破,瓶颈', '2026-04-11 19:00:00'),
(44, 0.7200, 'positive', '正念,冥想,平静', '2026-04-12 17:00:00'),
(45, 0.8900, 'positive', '爬山,户外,期待,恢复', '2026-04-13 10:00:00'),
(46, 0.5500, 'neutral', '考研,图书馆,辛苦,充实', '2026-03-20 22:00:00'),
(47, 0.8600, 'positive', '模考,成绩,进步', '2026-03-28 18:00:00'),
(48, 0.7800, 'positive', '室友,关系,主动,沟通', '2026-04-02 20:00:00'),
(49, 0.2800, 'negative', '背单词,崩溃,记忆', '2026-04-06 23:00:00'),
(50, 0.7500, 'positive', '学习方法,记忆法,有效', '2026-04-09 19:00:00'),
(51, 0.9000, 'positive', '放假,电影,心情', '2026-04-12 16:00:00'),
(52, 0.6200, 'neutral', '高数,定理,证明,搞懂', '2026-04-13 21:00:00'),
(53, 0.8300, 'positive', '考研,决定,计划', '2026-04-08 19:00:00'),
(54, 0.7800, 'positive', '导师,研究方向,信心', '2026-04-11 17:00:00'),
(55, 0.8800, 'positive', '状态,早起,跑步,精神', '2026-04-13 08:00:00');

-- 补充更多测评记录（让 student1 有更多测评历史）
INSERT INTO `assessment` (`user_id`,`scale_id`,`answers`,`total_score`,`factor_scores`,`report`,`created_at`) VALUES
(5, 1, '{"1":1,"2":2,"3":1,"4":2,"5":1,"6":1,"7":1,"8":1,"9":1,"10":1}', 12.00, '{"躯体化":1,"强迫症状":2,"人际敏感":1,"抑郁":2,"焦虑":1,"敌对":1,"恐怖":1,"偏执":1,"精神病性":1,"其他":1}', '评估等级: 正常\n经过一段时间的调整，您的心理状态已恢复良好，请继续保持。', '2026-04-05 10:00:00'),
(6, 2, '{"1":2,"2":3,"3":1,"4":2,"5":3,"6":2,"7":1,"8":2,"9":3,"10":3}', 22.00, '{"抑郁情绪":2,"生理障碍":2.5,"精神运动":2,"心理障碍":2.25}', '评估等级: 正常\n您的抑郁指标回到正常范围，请继续保持积极心态。', '2026-04-08 14:00:00'),
(7, 2, '{"1":1,"2":3,"3":1,"4":1,"5":4,"6":1,"7":1,"8":1,"9":4,"10":4}', 21.00, '{"抑郁情绪":1.67,"生理障碍":2.5,"精神运动":1,"心理障碍":2.5}', '评估等级: 正常\n您尚无抑郁倾向，请继续保持良好心态。', '2026-04-10 11:00:00'),
(9, 2, '{"1":2,"2":2,"3":2,"4":3,"5":2,"6":2,"7":2,"8":3,"9":2,"10":2}', 22.00, '{"抑郁情绪":2,"生理障碍":2.5,"精神运动":2,"心理障碍":2.25}', '评估等级: 正常\n情绪有所波动但整体在正常范围内。', '2026-04-12 15:00:00'),
(14, 1, '{"1":2,"2":2,"3":2,"4":2,"5":2,"6":2,"7":1,"8":1,"9":1,"10":2}', 17.00, '{"躯体化":2,"强迫症状":2,"人际敏感":2,"抑郁":2,"焦虑":2,"敌对":2,"恐怖":1,"偏执":1,"精神病性":1,"其他":2}', '评估等级: 正常\n您的心理健康状况良好。', '2026-04-06 10:00:00'),
(15, 2, '{"1":2,"2":3,"3":2,"4":2,"5":3,"6":2,"7":2,"8":2,"9":3,"10":3}', 24.00, '{"抑郁情绪":2.33,"生理障碍":2.5,"精神运动":2,"心理障碍":2.5}', '评估等级: 轻度\n存在轻度抑郁情绪，建议适当放松。', '2026-04-12 09:00:00');

-- 补充更多预约记录（让咨询师首页有今天的数据）
INSERT INTO `appointment` (`student_id`,`counselor_id`,`schedule_date`,`schedule_time`,`reason`,`status`,`feedback`,`rating`,`created_at`) VALUES
(5, 2, '2026-04-13', '09:00-11:30', '论文压力和情绪波动', 'confirmed', NULL, NULL, '2026-04-10 14:00:00'),
(12, 4, '2026-04-13', '14:00-16:30', '学业规划咨询', 'confirmed', NULL, NULL, '2026-04-11 10:00:00'),
(6, 2, '2026-04-13', '09:00-11:30', '考研压力咨询', 'pending', NULL, NULL, '2026-04-12 08:00:00'),
(14, 3, '2026-04-13', '14:00-17:00', '职业方向困惑', 'confirmed', NULL, NULL, '2026-04-11 15:00:00'),
(10, 4, '2026-04-14', '09:00-11:30', '就业焦虑', 'pending', NULL, NULL, '2026-04-12 16:00:00'),
(13, 2, '2026-04-15', '09:00-11:30', '情绪管理', 'pending', NULL, NULL, '2026-04-13 09:00:00');

-- 补充通知
INSERT INTO `notification` (`user_id`,`title`,`content`,`type`,`is_read`,`created_at`) VALUES
(5, '预约已确认', '您 2026-04-13 09:00-11:30 的心理咨询预约已被张心理老师确认', 'appointment', 0, '2026-04-11 10:00:00'),
(5, '测评完成通知', '您的SCL-90测评已完成，评估等级为正常，请查看详细报告', 'system', 0, '2026-04-05 10:30:00'),
(5, '情绪改善提醒', '恭喜！您近期的情绪状态有明显改善，请继续保持', 'alert', 0, '2026-04-12 08:00:00'),
(2, '新预约申请', '钱小红 申请了 2026-04-13 09:00-11:30 的心理咨询预约', 'appointment', 0, '2026-04-12 08:00:00'),
(2, '今日预约提醒', '您今天有2个咨询预约，请注意安排时间', 'system', 0, '2026-04-13 08:00:00'),
(4, '今日预约提醒', '您今天有1个咨询预约，请注意安排时间', 'system', 0, '2026-04-13 08:00:00'),
(3, '新预约申请', '杨小伟 申请了 2026-04-13 14:00-17:00 的心理咨询预约', 'appointment', 0, '2026-04-11 15:00:00'),
(6, '系统推荐', '根据您最近的学习状态，推荐您阅读《如何应对考试焦虑》', 'system', 0, '2026-04-10 09:00:00'),
(12, '预约已确认', '您 2026-04-13 14:00-16:30 的心理咨询预约已被王辅导老师确认', 'appointment', 0, '2026-04-12 09:00:00');

-- 补充日记点赞
INSERT INTO `diary_like` (`diary_id`,`user_id`,`created_at`) VALUES
(26,6,'2026-03-17 08:00:00'),(26,7,'2026-03-17 09:00:00'),(26,9,'2026-03-17 10:00:00'),
(27,6,'2026-03-19 08:00:00'),(27,7,'2026-03-19 09:00:00'),(27,8,'2026-03-19 10:00:00'),(27,9,'2026-03-19 14:00:00'),(27,10,'2026-03-19 15:00:00'),(27,12,'2026-03-19 16:00:00'),
(30,6,'2026-03-24 08:00:00'),(30,7,'2026-03-24 09:00:00'),(30,8,'2026-03-24 10:00:00'),(30,9,'2026-03-24 14:00:00'),(30,11,'2026-03-24 15:00:00'),
(34,6,'2026-04-02 08:00:00'),(34,7,'2026-04-02 09:00:00'),(34,9,'2026-04-02 10:00:00'),(34,10,'2026-04-02 14:00:00'),(34,11,'2026-04-02 15:00:00'),(34,12,'2026-04-02 16:00:00'),(34,13,'2026-04-02 17:00:00'),(34,15,'2026-04-03 08:00:00'),
(37,6,'2026-04-06 08:00:00'),(37,7,'2026-04-06 09:00:00'),(37,8,'2026-04-06 10:00:00'),(37,9,'2026-04-06 14:00:00'),(37,10,'2026-04-06 15:00:00'),(37,12,'2026-04-06 16:00:00'),(37,13,'2026-04-07 08:00:00'),
(39,6,'2026-04-08 08:00:00'),(39,7,'2026-04-08 09:00:00'),(39,10,'2026-04-08 10:00:00'),(39,12,'2026-04-08 14:00:00'),(39,15,'2026-04-08 15:00:00'),
(40,6,'2026-04-09 08:00:00'),(40,7,'2026-04-09 09:00:00'),(40,8,'2026-04-09 10:00:00'),(40,9,'2026-04-09 14:00:00'),(40,12,'2026-04-09 15:00:00'),(40,13,'2026-04-09 16:00:00'),
(43,6,'2026-04-12 08:00:00'),(43,7,'2026-04-12 09:00:00'),(43,9,'2026-04-12 10:00:00'),(43,12,'2026-04-12 14:00:00'),
(45,6,'2026-04-13 11:00:00'),(45,7,'2026-04-13 12:00:00'),(45,8,'2026-04-13 13:00:00'),(45,9,'2026-04-13 14:00:00'),(45,10,'2026-04-13 15:00:00'),
(47,5,'2026-03-29 08:00:00'),(47,7,'2026-03-29 09:00:00'),(47,8,'2026-03-29 10:00:00'),(47,9,'2026-03-29 14:00:00'),(47,10,'2026-03-29 15:00:00'),(47,12,'2026-03-29 16:00:00'),
(48,5,'2026-04-03 08:00:00'),(48,7,'2026-04-03 09:00:00'),(48,9,'2026-04-03 10:00:00'),(48,10,'2026-04-03 14:00:00'),(48,12,'2026-04-03 15:00:00'),
(51,5,'2026-04-13 08:00:00'),(51,7,'2026-04-13 09:00:00'),(51,8,'2026-04-13 10:00:00'),(51,9,'2026-04-13 11:00:00'),(51,10,'2026-04-13 12:00:00'),(51,12,'2026-04-13 13:00:00'),(51,13,'2026-04-13 14:00:00'),
(53,5,'2026-04-09 08:00:00'),(53,8,'2026-04-09 09:00:00'),(53,9,'2026-04-09 10:00:00'),(53,12,'2026-04-09 14:00:00'),(53,14,'2026-04-09 15:00:00'),
(55,5,'2026-04-13 09:00:00'),(55,6,'2026-04-13 10:00:00'),(55,7,'2026-04-13 11:00:00'),(55,9,'2026-04-13 12:00:00'),(55,10,'2026-04-13 13:00:00'),(55,12,'2026-04-13 14:00:00');

-- 补充日记评论
INSERT INTO `diary_comment` (`diary_id`,`user_id`,`content`,`created_at`) VALUES
(26, 7, 'AI课确实很有意思！', '2026-03-17 08:30:00'),
(27, 6, '下次叫上我！', '2026-03-19 08:30:00'),
(30, 9, '跑步确实是最好的释压方式', '2026-03-24 08:30:00'),
(34, 12, 'Vue yyds！', '2026-04-02 08:30:00'),
(34, 7, '大佬带带我', '2026-04-02 09:30:00'),
(37, 6, '终于解放了！', '2026-04-06 08:30:00'),
(39, 8, '春天的校园真美', '2026-04-08 08:30:00'),
(40, 9, '编程比赛参与了就是赢', '2026-04-09 08:30:00'),
(43, 6, '论文加油！你可以的', '2026-04-12 08:30:00'),
(45, 7, '一起爬山！', '2026-04-13 11:30:00'),
(47, 5, '进步这么大！厉害', '2026-03-29 08:30:00'),
(51, 5, '劳逸结合很重要', '2026-04-13 09:00:00'),
(53, 5, '考研加油！', '2026-04-09 08:30:00'),
(55, 6, '早起跑步真的精神好', '2026-04-13 10:30:00');
