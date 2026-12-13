// A station pairs Lin's question with the reply, the relevant rule and an optional example.
const sources = {
  scope:'flow/tiers', goal:'flow/discovery', plan:'flow/discovery',
  confirm:'flow/gates', verify:'flow/record', review:'flow/gates',
  urgent:'flow/lifecycle', handoff:'paradigms/verification-and-delivery'
};
function stop(x,y,label,title,proof,type,why,action,example) {
  return {x,y,label,title,proof,type,why,action,example};
}

const scenarios = [
  {
    name:'新项目|New idea',
    ask:'有个想法，从哪儿开始？|Where do I start?',
    bridge:'小林是摄影师。每次交完照片，她还得翻表看谁没付尾款。|Lin is a photographer. After each shoot she checks a spreadsheet to see who still owes her money.',
    questions:[
      "为什么先问提醒谁？|Why ask who needs the reminder?",
      "哪些事得等小林点头？|What needs Lin’s approval?",
      "这一步要小林决定什么？|What does Lin decide here?",
      "为什么请另一个 AI 试？|Why a second AI?",
      "名单对了，就能发了吗？|Does a correct list mean it’s ready to send?"
    ],
    prompt:'我有个想法，咱们先聊聊谁会用它、现在最麻烦的是什么。帮我想个最省事的办法试一试，等我点头再动手。|I have an idea. Ask me who it’s for and what’s difficult today. Suggest a simple way to test it and wait for my go-ahead.',
    options:['我先看草稿|Let me check drafts','我想自动发|Send automatically'],
    route: answers=>{
      const auto=answers[1]===1;
      return [
        stop(898,808,'聊需求|The idea',
          '尾款我都记在表里，可一忙就忘了催。能帮我做个提醒吗？|I track payments in a spreadsheet, but I forget to follow up when I’m busy. Can you help?',
          '可以。咱们做个小工具，每天帮你查一遍表。你想让它提醒你，还是给客户发消息？|How about a little tool that checks your spreadsheet every morning? Should it remind you or contact your clients?',
          'goal','提醒小林，只要列出快到期的订单。提醒客户，就得想清楚给谁发、什么时候发。Piton 让助手先问清这件事，再往下做。|Lin might just need a list of upcoming payments. Contacting clients means deciding who gets a message and when. Piton prompts the assistant to ask first.',
          '看看小林想提醒谁|Who does Lin have in mind?'),
        stop(1090,644,'谁来发|Who sends?',
          '提醒客户吧。到期前一天发封邮件，付过钱的就别催了。|Email the client a day before the payment is due. Skip anyone who’s already paid.',
          '好，只看明天到期、还没付的那几笔。邮件写好了，你想先看一眼再发，还是让工具到点自动发？|Got it. Just unpaid balances due tomorrow. Would you like to check each draft yourself or have the tool send it on schedule?',
          'confirm','小林选的是以后怎么发。哪怕选了自动发，第一次给真实客户发邮件前，助手也得拿名单给她确认。|Lin is choosing how the tool should work. Even if she chooses automatic reminders, she still gets to approve the first recipients before any real email goes out.',
          '看看怎么做|See the plan'),
        stop(auto?1320:1128,474,auto?'邮箱授权|Access':'客户表|Client list',
          auto?'自动发的话，得把邮箱密码给你吗？|Do you need my password to send email?':'我就二十来个客户，还能接着用原来那张表吗？|I only have about twenty clients. Can I keep my spreadsheet?',
          auto?'不用给我密码。先模拟一次，看看早上九点会发给谁。名单你来定，邮箱也由你在自己的电脑上授权。|Keep your password to yourself. Let’s preview who would get an email at 9 a.m. You choose the recipients and grant access on your own computer.':'当然。你照旧在表里勾掉已付款的订单。每天早上九点，工具把邮件写成草稿，等你看过再发。|Yes. Keep marking paid orders in your spreadsheet. At nine each morning the tool will prepare drafts for you to check and send.',
          'plan',auto?'选择自动发送，只定了要做的功能。谁能收到第一封邮件，还得小林自己选。她没同意之前，可以试生成草稿，不能真的发。|Choosing automation sets the goal. Lin still picks the trial recipients. Until then, the assistant can prepare drafts but cannot send them.':'沿用客户表，小林自己就能改名单。另建数据库还要有人升级、备份。Piton 要求助手把维护的麻烦也算进去，让她自己选。|Lin can maintain her sheet herself. A database needs upgrades and backups. Piton asks the assistant to explain that cost before she chooses.',
          '请另一个 AI 查查名单|Ask a second AI to check the list'),
        stop(auto?1412:1270,285,'查邮箱|Recheck',
          '我最怕催错人。能帮我再查一遍名单吗？|I’d hate to chase the wrong person. Could you double-check the list?',
          '我发现有位客户没留邮箱，却也生成了草稿。那一格里藏着三个空格。等助手改好，我再试两次，一次留空，一次只填空格。|I tried a customer whose email cell looked empty. The tool wrote a draft anyway. The cell contained three spaces. Once the coding assistant fixes it, I’ll retest both cases.',
          'review','按 Piton 的规则，复查要交给没参与开发的 AI。写代码的助手只试过把邮箱删空，复查时换了个填法，才发现漏掉了这种情况。|Piton calls for a review by an AI that didn’t write the code. The original test used an empty cell. Trying a cell full of spaces caught the bug.',
          '改好以后再试一次|Check the fix'),
        stop(1347,89,'看结果|Result',
          '这回呢？还有谁不该收到提醒？|How did the retest go? Is anyone still on the list who shouldn’t be?',
          auto?'复查过了。付过款的、没留邮箱的、只填了空格的都跳过了。自动发送还没开。你想先选哪三位客户试发？|The retest passed. We skipped paid orders and blank addresses, including cells with just spaces. Automatic sending is still off. Which three clients would you pick for a trial?':'复查过了。付过款的、没留邮箱的、只填了空格的都跳过了。这封是给明天到期的客户写的，等你看完再发。|We checked again. Paid orders and blank addresses, including cells with just spaces, are off the list. Here’s a draft for you to review before sending.',
          'handoff','记录里写着怎么用这几笔订单再试一次。小林能自己核对名单，至于邮件能不能送到，还得等她同意试发后才知道。|Lin can follow the recorded steps to check the list herself. Actual delivery still needs a trial with her permission.',
          null,auto?['自动发送计划|Proposed schedule','每天上午 9 点 · 等你确认试发名单并授权邮箱|Daily at 9 a.m. · Pending recipients and email access']:['邮件草稿|Draft email','你好，提醒一下，咱们约好明天结清拍摄尾款。转好后跟我说一声就行，谢谢！|Hi, just a reminder that the balance for our shoot is due tomorrow. Please let me know once you’ve paid. Thanks!'])
      ];
    }
  },
  {
    name:'已有项目|Existing project',
    ask:'做了一半，怎么接着做？|How do I pick up unfinished work?',
    bridge:'核对名单时，小林想起了以前做了一半的订单页。|Checking the list reminds Lin of an orders page she started months ago.',
    questions:[
      "Piton 怎么看出哪里没做完？|How does Piton spot unfinished work?",
      "为什么要先问谁在用？|Why ask who uses it?",
      "怎么知道改对了？|How can Lin check the result?",
      "换个会话还能接着做吗？|How does the next session pick up?"
    ],
    prompt:'先别改代码。陪我把用户每天要走的那几步试一遍，告诉我哪儿能用、哪儿走不通，咱们再定先补什么。|Before editing code, walk through what people do every day. Show me what works and where they get stuck. Then we can decide what to fix first.',
    options:['平时就我用|Just me','同事也要用|My team too'],
    route: answers=>{
      const team=answers[1]===1;
      return [
        stop(1010,794,'试用|Try it',
          '以前我还做过一个订单页。能用它查谁没付尾款吗？|I started building an orders page a while back. Could I use it to see who still owes me?',
          '我试了。订单能打开，可点了“未付款”，按钮亮了，付过钱的订单还在。你平时想在这页上看什么？|I tried it. Orders open, but when I click “Unpaid”, the button lights up and paid orders stay on the list. What would you like to see when you open it?',
          'goal','接手旧项目时，助手先按用户的做法走一遍。按钮有反应和筛选真的生效，是两件可以分别核对的事。|The assistant tries the actual workflow first. A button responding to a click and a list showing the right results are two separate checks.',
          '说说我平时怎么用|How I use it'),
        stop(1280,592,'谁在用|Who uses it?',
          '我就想点一下，看谁还没结账，省得每天翻表。|I just want to see unpaid orders in one click. That would save me going through the spreadsheet every day.',
          '那就先把“未付款”这项做好。平时只有你看，还是也有同事帮你跟单？要是几个人一起用，得先说好谁能看哪些订单。|Let’s start with the unpaid orders. Is this page just for you, or does someone help with follow-ups? If you share it, we’ll need to agree on who can see which orders.',
          'confirm','同样一句“把筛选做好”，一个人用和多人用，工作量差很多。Piton 让助手把这个区别说清楚，再请小林决定。|Filtering one list and sharing orders across a team involve different work. Lin gets to weigh the difference before choosing.',
          '看看先做什么|What comes first?'),
        stop(team?1460:1130,420,team?'谁能看|Access':'试两单|Two orders',
          team?'那同事会看到我所有客户吗？|Would my coworkers see all my clients?':'能让我一眼看出筛得对不对吗？|How will I know the filter works?',
          team?'现在这张表没记谁负责哪一单。要是同事只能看自己的客户，我们得先把负责人记上，再试试他能不能打开别人的订单。|Right now, orders don’t have an owner. If each person should only see their own clients, we need to record assignments and test whether someone else’s order can be opened.':'咱们挑两笔订单，一笔付过，一笔没付。点一下“未付款”，应该只剩没付的那笔。清掉筛选，两笔都得回来。|Pick two orders, one paid and one unpaid. Select “Unpaid” and only the second should remain. Clear the filter and both should come back.',
          'plan',team?'藏起一行订单，别人仍可能用链接打开。助手要把“别人直接打开链接时会怎样”也写进测试。|Hiding a row may leave the order accessible by link. The test has to cover opening that link directly.':'先约好一眼就能判断对错的结果。以后助手说“筛选做好了”，小林拿这两笔订单就能试。|The two orders give Lin a quick check she can run herself when the assistant says the filter works.',
          '下次从哪儿接着做？|Where do we pick up next time?',
          team?null:['应该看到|Expected','全部 2 笔　 →　 未付款 1 笔　 →　 全部 2 笔|All 2　 →　 Unpaid 1　 →　 All 2']),
        stop(1347,89,'下次继续|Next time',
          '行。那我下回再来，还得从头讲吗？|Will I have to explain all this again next time?',
          team?'不用。我在项目里记下了今天试过的结果。下次先跟你定谁能看哪些订单。今天没改代码。|No. I saved today’s findings in the project. Next time we’ll agree on who can see each order. I haven’t changed the code.':'不用。我把结果记在项目里了。订单能打开，“未付款”还筛不准。下次拿那两笔订单接着试，其他按钮先不动。今天没改代码。|No. I saved a note in the project. Orders open, but the unpaid filter still shows paid orders. We’ll start with those two orders next time. No code changed today.',
          'scope','目标、试过的结果和还没决定的事会写进项目文件。换个会话，助手也可以读记录接着做。要动手时，再按这件事的影响安排确认和检查。|The goal, test results and open questions stay in project files. A new session can pick up there and plan the checks for the agreed work.')
      ];
    }
  },
  {
    name:'小改动|Small edit',
    ask:'只想改几个字，也要这么麻烦吗？|What if I only need a wording change?',
    bridge:'订单页先放一放。小林回去看草稿，却迟迟没敢点“生成”。|Back at the reminder tool, Lin hesitates over the Generate button.',
    questions:[
      "改几个字也要先问吗？|Does a label need approval?",
      "只看改完的截图够吗？|Would a screenshot be enough?",
      "小改动会留下什么？|What gets recorded?"
    ],
    prompt:'我只想改一处。先看看会不会影响别的地方。要是只改这里就行，改完把前后效果给我看。要动到别处，先告诉我。|I need one small edit. Check what else it might affect. If it stays local, make the change and show me before and after. Ask before going further.',
    route:()=>[
      stop(1140,799,'改字|Label',
        '每次点“生成”，我都怕邮件直接发出去。改成“预览提醒”吧。|Every time I click “Generate” I worry it’ll send the email. Can we call it “Preview reminder”?',
        '我看过了，点这个按钮只会出草稿。我就改按钮上的字，原来的功能不动。|I checked. It only creates a draft. “Preview reminder” is clearer. I’ll change the label and leave the click behavior alone.',
        'scope','助手先查按钮实际会做什么。只改文字、能单独验证，就不用小林每一步都点头。如果牵涉真实发信，助手得先停下来问她。|A local wording change can proceed after checking the button. A real send needs a fresh risk assessment and Lin’s permission.',
        '点一下试试|Try the button'),
      stop(1220,482,'点一下|Test',
        '你替我点一下试试，真不会发出去吧？|Could you try it? I want to be sure no one gets an email.',
        '我用同一笔订单，改名之前点了一次，改完又点了一次。两次看到的草稿一样，也都没发邮件。|I used the same order before and after the rename. Both clicks opened the same draft. Neither sent email.',
        'verify','只看按钮上的字，很容易漏掉点下去以后的变化。Piton 让助手把实际试过的步骤和结果留下来，方便小林复查。|Looking at a label won’t catch a change in behavior. Piton asks the assistant to save the steps and results so Lin can check for herself.',
        '以后改字还要等我吗？|Will you need my approval next time?',
        ['同一笔订单|Same order','生成　 →　 预览提醒|Generate　 →　 Preview reminder']),
      stop(1347,89,'看记录|Record',
        '下次再改这种小地方，还得等我回消息吗？|Do you need me to reply every time we tweak a label?',
        '不用。像这次，我改完试一下，把结果留给你看就行。要是哪天想让这个按钮真的发邮件，我得先问你发给谁。|No. For a label change I can test it and show you the result. If you want the button to send email someday, I’ll ask who should get it first.',
        'handoff','小改动由小林事后核对，不另外安排独立评审。她可以在任务记录里找到改了什么、怎么试的、当时看到了什么。|Lin can inspect this small change afterward without a separate review. The task record shows the edit, the test and its result.')
    ]
  },
  {
    name:'新功能|New feature',
    ask:'做到一半，又有了新想法怎么办？|Can I change my mind halfway through?',
    bridge:'有位客户想把尾款分两次付。|A client asks to pay in two installments.',
    questions:[
      "什么时候该请小林确认？|When does Lin decide?",
      "要把前面的事再问一遍吗？|Does everything need approval again?",
      "模拟能试出什么？|What can a dry run prove?",
      "复查时看的是哪一版？|Which version gets reviewed?",
      "怎么核对最后的收件人？|How can Lin check the recipient list?"
    ],
    prompt:'我想加个功能。先和我说清楚这回要做什么、哪些先不做，再举个我能自己验收的例子。等我确认后再写代码，做完请另一个 AI 复查。|I want to add a feature. Agree with me on what to include, what to leave out and an example I can test. Wait for my reply, then build it and get a separate AI to review it.',
    options:['也给我一份|Send me a copy','还是只发给客户|Clients only'],
    route:answers=>{
      const copy=answers[1]!==1;
      return [
        stop(918,806,'分两期|Two payments',
          '这笔尾款一共 1600 元，客户已经付了一半。可别再让他付全款。|The balance was 1,600 yuan. My client paid half already. Please don’t ask for the full amount again.',
          '那就只提醒剩下的 800 元。比如第二笔明天到期，今天就给他写一封 800 元的提醒。这样对吗？|So we’ll only remind them about the remaining 800 yuan. If the second payment is due tomorrow, we’ll prepare that reminder today. Is that right?',
          'confirm','动手前，助手把改动和例子摆在一起问。小林一次就能确认两件事，什么时候提醒、提醒多少钱。|The assistant puts the change and its test case together. Lin can confirm when the reminder goes out and how much it should show in one reply.',
          '我还想到一件事|One more thing'),
        stop(1178,666,'发给谁|Recipients',
          '对，就提醒剩下的 800 元。我也想收一份，行吗？|Yes, just the remaining 800 yuan. Could I get a copy too?',
          '可以。要是一天提醒十位客户，你也会收到十封邮件。每封都要一份，还是想看时再打开预览？|Sure. On a day with ten reminders, you’d get ten emails too. Would you like a copy every time, or would you rather check the preview when you need it?',
          'confirm','原来同意的是按期提醒客户。新增收件人得单独问，已经说好的分期规则照旧。小林不答复，助手就不能把她加进去。|The installment schedule still stands. Adding a recipient needs a separate answer. Without one, the assistant can’t include Lin.',
          '试发一次|Simulate a send'),
        stop(copy?1400:1095,502,copy?'发两份|Copy':'只发一份|Client only',
          copy?'那我收到的金额，跟客户看到的一样吧？|Will my copy show the same amount as the client’s?':'那我想看金额时，上哪儿看？|Where can I check the amount without a copy?',
          copy?'对。我模拟发了一次，两封都写着 800 元。你看一下收件人和金额。|Yes. I ran a simulation. Both messages show 800 yuan. Here are the recipients and amounts.':'打开预览就能看。我模拟了一次，名单里只有客户，提醒的金额是 800 元。|Open the preview. I ran a simulation and only the client is listed, with 800 yuan due.',
          'verify','这里用 800 元举例。模拟能核对名单、金额和份数，不会往真实邮箱发信。要真的发，还得小林授权。|The 800 yuan is illustrative. A simulation checks addresses, amounts and counts without sending email. A live send still requires permission.',
          '让另一个 AI 再核对一遍|Ask another AI to double-check',
          ['模拟邮件|Simulated email',copy?'客户一份，自己一份　·　各写 800 元|One each, both for ¥800':'只有客户一份　·　800 元|Client only, ¥800']),
        stop(1250,298,'复查|Review',
          copy?'我后来才说也想收一份。你查的时候算上我了吗？|I asked for a copy later. Did you check that too?':'我最后说不用给我发了。你查的是这一版吗？|I decided against a copy. Did you check that version?',
          copy?'我拿到的是更新后的约定。我又试了一笔第一期付清的订单，客户和你的副本里都只写了第二期的金额。|I have the updated instructions. I tried another order with the first payment settled. Both copies showed only the second amount.':'我对过你的回复了，这版只发给客户。我另外试了一笔第一期付清的订单，模拟名单里没有你，金额也只算了第二期。|I checked your reply. This version is for clients only. I tried a second order. Your address stayed out and only the unpaid installment appeared.',
          'review','复查的 AI 没参与开发。它要看最新的决定、改动版本和能重跑的测试。评审后如果代码又变了，受影响的地方还要再查。|The reviewer didn’t write the code. It checks the latest decisions, revision and repeatable tests. Later changes need another review wherever they affect the result.',
          '看看最后能用到哪一步|What’s ready?'),
        stop(1347,89,'能发了吗|Ready?',
          '那这封邮件，今天会自动发出去吗？|Will this reminder go out automatically today?',
          copy?'还不会。刚才只是模拟，客户和你各一份，金额都对。真的要发，得先跟你确认名单和时间。|Not yet. We simulated a copy for each of you and the amounts matched. I still need the recipients and time confirmed before a live send.':'还不会。刚才模拟出来的名单里只有客户，没有你。等你确认名单和时间，我们再试着真的发一封。|Not yet. Only the client appeared in the simulation. We’ll try one live email once you confirm who and when.',
          'handoff','交付记录会把模拟过的结果和还没试过的真实发送分开写。小林能查回自己的原话，核对最后的名单有没有照办。|The handoff separates simulation results from untested delivery. Lin can look up her reply and compare it with the final list.')
      ];
    }
  },
  {
    name:'紧急修复|Urgent fix',
    ask:'客户收到两封一样的邮件，怎么办？|What if a reminder goes out twice?',
    bridge:'开了自动发送后，假如有人一早就收到了两封提醒呢？|Suppose automatic reminders are on and a client gets two emails one morning.',
    questions:[
      "情况紧急，可以先做什么？|What can happen right away?",
      "还没查完，为什么先汇报？|Why report before the investigation ends?",
      "还缺的记录什么时候补？|When are the missing logs due?",
      "谁决定什么时候再发？|Who decides when to resume?"
    ],
    prompt:'线上出了紧急问题。先查谁受影响、怎么尽快恢复，把操作的影响告诉我。等我授权再动线上，恢复后马上告诉我还有什么没查完。|There’s an urgent live issue. Find out who is affected, how to restore service and what that will change. Wait for permission to act. Report outstanding checks as soon as service is restored.',
    route:()=>[
      stop(1140,802,'先问清|Impact',
        '客户说同一封提醒收了两遍。快帮我停一下！|A client got the same reminder twice. Can you stop it now?',
        '有三位客户收到了两封。我可以先关掉自动发送，预览照常用。这样一来，其他客户的提醒也会暂停。可以吗？|Three clients got duplicates. I can pause automatic sending and keep previews working. That would pause reminders for everyone. Is that okay?',
        'urgent','小林明确说了情况紧急。助手先告诉她影响到谁、能退回到哪一步、暂停后会影响什么，再在她允许的范围内处理。|Lin flagged an emergency. The assistant explains the impact and the safe fallback, then acts within her permission.',
        '先停发，看看情况|See what a pause does'),
      stop(1440,650,'停发|Pause',
        '可以，先停。现在还在往外发吗？|Yes, pause it. Is anything still going out?',
        '已经停了，现在只能预览。我还得查一件事，今天提醒过的人，会不会又出现在名单上。|It’s paused. Only previews are available. I still need to check whether people we’ve already reminded today show up on the list again.',
        'urgent','一恢复到只出草稿，助手就要马上告诉小林结果。就算日志还没查完，也得把不确定的地方讲出来。|The assistant reports the return to draft mode right away and flags what’s uncertain, even before all the logs are in.',
        '早上发生了什么？|What happened this morning?',
        ['上午 9:40|9:40 AM','自动发送已暂停，仍可预览|Sending paused · Previews available']),
      stop(1220,410,'查原因|Investigate',
        '对，先只留预览。我想起来了，早上我好像又手动点了一次。|Yes, keep it in preview mode. I think I clicked Run again this morning.',
        '可能九点自动发了一次，九点零五分又手动发了一次。两次的完整记录还没拿到，我先用预览试试。|It might have run on schedule at nine and again by hand at 9:05. I’m still waiting for both logs. I can try it in preview mode.',
        'confirm','小林要核对刚才处理了哪些事。还缺的两份运行记录也要写清期限。按默认的 24 小时算，最晚明早 9:40 补齐。|Lin checks the response scope. Both missing logs get a deadline. With the default 24 hours from recovery, they’re due tomorrow at 9:40 AM.',
        '看看下午查到了什么|See the afternoon update'),
      stop(1347,89,'再跑一次|Retest',
        '那再点一次试试？这次别真发啊。|Could you run it again without actually sending anything?',
        '我只试了预览，没发邮件。那三个人又上了名单。修好后再用今天的记录试，第一遍就得跳过他们。你看过结果，再决定什么时候恢复发送。|I only ran a preview. Nothing went out, but all three names came up again. Once it’s fixed, the very first rerun with today’s records should skip them. You can check the result and decide when to resume sending.',
        'urgent','助手把这次发现记回原来的事故里。等同一客户同一天只会收到一次提醒这件事验证过了，再请小林决定什么时候恢复发送。|The finding stays with the original incident. After testing the one-reminder-per-client-per-day rule, Lin decides when to resume sending.')
    ]
  }
];
