# Java
最后核对：2026-12-07
官方来源：
- https://docs.oracle.com/en/java/javase/25/install/overview-jdk-installation.html
- https://docs.oracle.com/en/java/javase/25/docs/specs/man/java.html

解决的用户问题 = 用 Java 编写业务逻辑，并打包成可运行的应用。
前置条件 = 安装 JDK。接入现有项目时，按项目的启动方式准备需要的 JAR 文件或模块。
适合谁 = 已有 Java 经验的用户或团队，或要给现有 Java 系统加功能的项目。
更省的做法 = 已有系统能通过现成接口完成任务时，直接调用该接口，省去新建 Java 应用。
维护成本与风险 = 维护项目的 JDK 和启动配置。更新依赖后，核对启动时是否还能找到应用所需的类和模块。
命中的风险类别 =
- 依赖：应用启动依赖 JDK，查找所需类或模块时还依赖应用的启动配置。
验证方法 = 运行 `java --version` 确认命令可用，再按项目的方式启动应用并验证一项已有功能。
