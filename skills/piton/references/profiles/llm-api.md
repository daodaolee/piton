# 调用大模型
最后核对：2026-12-07
官方来源：
- https://platform.claude.com/docs/en/get-started
- https://platform.claude.com/docs/en/manage-claude/api-keys
- https://platform.claude.com/docs/en/build-with-claude/structured-outputs#data-extraction
- https://platform.claude.com/docs/en/about-claude/pricing
- https://platform.claude.com/docs/en/api/rate-limits
- https://platform.claude.com/docs/en/about-claude/glossary
- https://platform.claude.com/docs/en/about-claude/model-deprecations
- https://platform.claude.com/docs/en/test-and-evaluate/develop-tests
- https://platform.openai.com/docs/guides/production-best-practices
- https://platform.openai.com/docs/api-reference/authentication
- https://platform.openai.com/docs/guides/structured-outputs
- https://platform.openai.com/docs/pricing
- https://platform.openai.com/docs/guides/rate-limits
- https://platform.openai.com/docs/guides/latency-optimization
- https://platform.openai.com/docs/deprecations
- https://platform.openai.com/docs/guides/evaluation-best-practices

解决的用户问题 = 让产品调用大模型服务来写文字、回答问题或从资料中提取信息。
前置条件 = 用密钥接入时，需要服务商账号和 API 密钥。用服务端环境变量或密钥管理服务保存密钥，避免放进浏览器或其他客户端代码。
适合谁 = 需要回答用户自由表述的问题，或要从发票、文章等文本中提取指定字段的产品。
更省的做法 = 只需判断文字是否等于已知答案或包含指定关键词时，用程序直接匹配即可省去模型调用。
维护成本与风险 = 文本生成按输入和输出用量计费，服务商设有调用速率和支出上限。生成回复需要等待，同样的输入可能得到不同的输出。服务商会退役旧模型，使用这些模型的产品需要更换模型。
命中的风险类别 =
- 权限与认证：接口通过 API 密钥验证调用身份。
- 安全配置：随请求提交的用户数据会交给外部服务商处理。
- 依赖：功能依赖外部接口和所选模型，模型退役后原请求会失败。
验证方法 = 用一组固定样例发起调用，逐条检查输出是否满足预先写好的标准。上线前写明成功标准和对比基线，改提示词或更换模型后重跑样例。
