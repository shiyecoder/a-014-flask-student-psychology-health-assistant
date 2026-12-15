# 基于Flask+Vue的大学生心理健康助手系统设计与实现

**项目编号** `A-014`  
**技术栈** Flask / Vue

需要源码、SQL 或配套资料，请通过[领取说明](https://github.com/shiyecoder/project-showcase/blob/main/GET-PROJECT.md)里的微信或抖音联系，发送「领取项目 A-014，基于Flask+Vue的大学生心理健康助手系统设计与实现」。具体材料以回复为准。

## 项目简介

本系统是一个面向高校的大学生心理健康助手平台，采用 B/S 架构，核心创新点是引入自然语言处理（NLP）情感分析技术，实现从"被动治疗"到"主动关怀"的服务模式转变。系统集记录、监测、干预、咨询于一体，为学生提供私密化心理健康服务。

系统根据学生情绪状态智能推荐治愈、舒缓、成长类心理健康资源，学生可浏览资源中心、查看资源详情并下载附件文件。

#### 适用角色

- **学生**　系统主要使用者，进行日记记录、心理测评、查看情绪报告、预约咨询。
- **咨询师**　心理咨询师，设置排班、处理预约、查看学生档案。
- **管理员（心理老师）**　系统管理者，进行系统配置、预警监控、全局数据管理。
- 角色列表（角色名称、编码、描述、状态）。
- **分配菜单权限（弹出对话框**　树形多选菜单列表，勾选该角色可访问的菜单）。
- **3个默认角色**　管理员(admin)、咨询师(counselor)、学生(student)。

#### 核心功能

支持学生、咨询师、管理员三种角色注册。

**权限控制**

不同角色登录后展示不同的操作界面和菜单。接口级别权限校验（装饰器/中间件）。

量表题目管理（题目内容、选项、分值配置）。

量表列表展示（名称、描述、题目数、预计用时）。

**自动评分与报告生成**

根据用户提交的答案自动计算各因子得分。SCL-90：躯体化、强迫症状、人际敏感、抑郁、焦虑、敌对、恐怖、偏执、精神病性等因子。报告可视化展示（雷达图/柱状图）。

**心理健康档案**

- **档案内容**　基本信息、测评历史、情绪记录、咨询记录。
- 支持历史测评记录的查询与对比。

支持纯文本和图文混排形式发布心情日记。

日记列表展示（时间轴模式，模拟社交软件风格）。

对用户提交的日记文本进行自动语义分析。

- **记录字段**　日记ID、情感分值、情绪类别、分析时间、关键词提取。

展示近一周 / 近一个月 / 自定义时间段的情绪分值变化趋势。

饼图展示当月情绪类别分布（积极/平和/消极占比）。

日历热力图形式展示每日情绪状态。

- **包含**　平均情绪分值、波动幅度、高频情绪关键词、建议。

根据用户情绪评分和测评结果进行智能匹配。

资源分类管理（按情绪类型、主题标签）。

弹出建议预约咨询的引导页面。

记录每次推荐的内容和用户反馈。

- **咨询师详情页**　完整信息、用户评价。

可设置每个时段的最大预约人数。

预约成功/被确认/被拒绝时发送站内通知。

**重点关注名单**

- **名单展示**　学生信息、预警原因、情绪趋势缩略图。
- 提示管理员及时进行人工干预与辅导。

按学院/年级/性别维度的心理健康数据统计。

#### 业务流程与规则

- **状态流转**　待确认 → 已预约 → 已完成 / 已取消。

**状态管理**

menuList — 当前角色的动态菜单树（从后端RBAC接口获取）。login() — 登录方法（调用API，存储Token和用户信息到localStorage）。fetchMenus() — 获取当前角色的菜单权限。

#### 系统设计

- **NLP 情感分析**　SnowNLP / Jieba 分词 + 情感词典。

**算法设计**

使用预训练的中文情感语料库（基于商品评论数据训练）。采用朴素贝叶斯(Naive Bayes)文本分类算法。输入一段中文文本，输出一个[0, 1]区间的情感分值。

## 界面截图

[![演示视频 00:13](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-014/01.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-014/01.jpg)
[![演示视频 00:23](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-014/02.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-014/02.jpg)

[![演示视频 00:34](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-014/03.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-014/03.jpg)
[![演示视频 00:52](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-014/04.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-014/04.jpg)

[![演示视频 01:08](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-014/05.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-014/05.jpg)
[![演示视频 01:39](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-014/06.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-014/06.jpg)

[![演示视频 02:11](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-014/07.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-014/07.jpg)
[![演示视频 02:48](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-014/08.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-014/08.jpg)

[![登录页面截图](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-014/09.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-014/09.jpg)

图片来自演示视频截帧、项目文档中的界面图。

### 演示视频

原项目包含演示视频。联系时发送「领取项目 A-014」，可一并询问对应视频。

[返回项目总目录](https://github.com/shiyecoder/project-showcase)
