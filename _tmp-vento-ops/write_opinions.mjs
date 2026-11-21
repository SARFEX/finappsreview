import fs from 'fs';
const GP = 'https://play.google.com/store/apps/details?id=money.vento.expense.tracker&hl=en_US&gl=US';
const H = 'https://www.reddit.com';
const data = [
  // ---- Reddit: r/HowToMen promo thread 1thdttx (comments from arctic-shift archive) ----
  {
    platform: 'reddit',
    url: H + '/r/HowToMen/comments/1thdttx/promo_tired_of_financial_apps_selling_my_data_i/ov7lwcf/',
    author: 'u/nate_bizzle_',
    date: '2026-07-02',
    quote: "Always keen to give a new budget app a try so I downloaded Vento. I generally use these apps purely for keeping track of a fortnightly food and grocery budget but Vento currently lacks the ability to set up fortnightly budgets. ... Other than that, I enjoy the look and feel of the app, even though the wealth of information and reporting is largely overkill for my simple use case. ... Nice work for now though 👌🏻",
    sentiment: 'mixed',
    topic: 'missing fortnightly budget support; likes look and feel'
  },
  {
    platform: 'reddit',
    url: H + '/r/HowToMen/comments/1thdttx/promo_tired_of_financial_apps_selling_my_data_i/ovtlek0/',
    author: 'u/nate_bizzle_',
    date: '2026-07-06',
    quote: "Been using Vento alongside another app for about a week now. Glad I read your update post regarding setting the default account, this has made transaction saving a little quicker.\n\nIs it possible to enable reordering and report removal on the Insights page? It's great that you have so many ways to represent spending data, but it would be nice to be able to adjust the view to fit your own use case.",
    sentiment: 'mixed',
    topic: 'one week of use: default-account update helps; wants customizable Insights page'
  },
  {
    platform: 'reddit',
    url: H + '/r/HowToMen/comments/1thdttx/promo_tired_of_financial_apps_selling_my_data_i/otmo2zh/',
    author: 'u/Friendly-Radish656',
    date: '2026-06-24',
    quote: 'I have just installed the app and I like it. Is there still a promo code available? Please? 🙂',
    sentiment: 'positive',
    topic: 'first install impression'
  },
  {
    platform: 'reddit',
    url: H + '/r/HowToMen/comments/1thdttx/promo_tired_of_financial_apps_selling_my_data_i/otoeiz3/',
    author: 'u/Friendly-Radish656',
    date: '2026-06-25',
    quote: 'Checked out the finer details, and all is there that I need except I cannot find a way to reconcile my accounts with the bank statement. I can list all transactions of an account between certain dates, but there is no starting balance. Or, in lieu of that, a way to lock previous entries. Am I missing something or could that be added to a future version?',
    sentiment: 'mixed',
    topic: 'no bank-statement reconciliation, starting balance or entry locking'
  },
  {
    platform: 'reddit',
    url: H + '/r/HowToMen/comments/1thdttx/promo_tired_of_financial_apps_selling_my_data_i/ondbri4/',
    author: 'u/Aggravating_Bison_32',
    date: '2026-05-23',
    quote: 'Really cool app—it feels so much cleaner than most options on the Play Store. Saw that currency issue  is already requested, so looking forward to that!',
    sentiment: 'positive',
    topic: 'cleaner than Play Store rivals; chart and currency feature wishes'
  },
  {
    platform: 'reddit',
    url: H + '/r/HowToMen/comments/1thdttx/promo_tired_of_financial_apps_selling_my_data_i/oms0dgp/',
    author: 'u/Gamil5',
    date: '2026-05-20',
    quote: "This looks so nice. Not far from my Excel spreadsheet. I won't have to learn how to use it. It's that logic.",
    sentiment: 'positive',
    topic: 'familiar Excel-like logic, easy to adopt'
  },
  // ---- Reddit: r/indiehackersindia thread 1thdxte ----
  {
    platform: 'reddit',
    url: H + '/r/indiehackersindia/comments/1thdxte/tired_of_financial_apps_selling_my_data_i_built/omtpe2a/',
    author: 'u/ILoveTolkiensWorks',
    date: '2026-05-20',
    quote: 'what is the point of ""256-bit encryption"" if the data stays on-device? Google Play says data is encrypted in transit. But why is transit even involved?\n\nAnd if a closed-source app claims to be secure, and 100% offline, that claim is, at best, dubious. Why not open source it?',
    sentiment: 'negative',
    topic: 'privacy/encryption claims doubted while app is closed-source'
  },
  {
    platform: 'reddit',
    url: H + '/r/indiehackersindia/comments/1thdxte/tired_of_financial_apps_selling_my_data_i_built/on0vh90/',
    author: 'u/nightrunner1709',
    date: '2026-05-21',
    quote: 'There is app called ivy wallet which is open source and exactly like this. Your app is not even open source how can we trust?',
    sentiment: 'negative',
    topic: 'closed-source trust concern vs open-source Ivy Wallet'
  },
  {
    platform: 'reddit',
    url: H + '/r/indiehackersindia/comments/1thdxte/tired_of_financial_apps_selling_my_data_i_built/on2oa7j/',
    author: 'u/cakes_and_candles',
    date: '2026-05-21',
    quote: 'Painfully obvious vibecoding. At least try to do good vibe coding',
    sentiment: 'negative',
    topic: 'perceived AI-generated code quality'
  },
  // ---- Google Play reviews (fetched via google-play-scraper) ----
  {
    platform: 'googleplay',
    url: GP,
    author: 'Jatin',
    date: '2026-05-19',
    quote: 'Tried a bunch of expense apps, but Vento is the one I\u2019ve stuck with. It\u2019s clean, fast, and doesn\u2019t overcomplicate things. Logging expenses is quick, and the insights actually make sense. Just feels well thought out overall.',
    sentiment: 'positive',
    topic: 'clean fast logging and sensible insights after trying rivals'
  },
  {
    platform: 'googleplay',
    url: GP,
    author: 'Thisev Jayawardhana',
    date: '2026-05-23',
    quote: 'Hands down the best UI and feature set for expense tracking on the market. It\u2019s so fluid and easy to use. I actually dropped my previous tracker of 3 months just to switch to this app. It\u2019s already an absolute masterpiece at its early stage. 5 stars well deserved!',
    sentiment: 'positive',
    topic: 'switched from previous tracker of 3 months'
  },
  {
    platform: 'googleplay',
    url: GP,
    author: 'YogaPrakash Selvaraj',
    date: '2026-07-09',
    quote: 'One of the best expense tracker apps with a clean, modern UI and smooth performance. My only request is to add subcategory support for Budgets. For example, under Vehicle, I should be able to create separate budgets for Fuel, Car Loan, and Maintenance instead of combining everything into one budget.',
    sentiment: 'mixed',
    topic: 'no subcategory support for budgets (4-star review)'
  },
  {
    platform: 'googleplay',
    url: GP,
    author: 'Gamil',
    date: '2026-05-25',
    quote: 'in few words: This app is slick. Right to the point, Easy to use, Great UI, reliable never crashed. Can add new expense in 10 sec. Also can monitor your budget and goals in sec on different dedicated panels. Finally, big up to the dev who\u2019s listening to users for new ideas.',
    sentiment: 'positive',
    topic: 'speed, stability and responsive developer'
  },
  {
    platform: 'googleplay',
    url: GP,
    author: 'Rohit Jindal',
    date: '2026-05-18',
    quote: 'I used the Cashew app earlier, but the level of customization sometimes felt overwhelming and made the UI look cluttered. Vento strikes a nice balance \u2014 clean UI with plenty of genuinely useful features.',
    sentiment: 'positive',
    topic: 'better balance than Cashew, comparison with previous app'
  },
  {
    platform: 'googleplay',
    url: GP,
    author: 'Sergio Mantilla',
    date: '2026-10-15',
    quote: 'So far so good! I was looking for something just like this. Great UI and great functionality. I\'ll try it for a few months Edit: Would be great to have a borrow and lend option and multicurrency accounts',
    sentiment: 'positive',
    topic: 'matches what he was looking for; wants borrow/lend and multicurrency'
  },
  {
    platform: 'googleplay',
    url: GP,
    author: 'Vishmith Hirushan',
    date: '2026-07-27',
    quote: 'Pls add option to delete and edit default category and tags',
    sentiment: 'neutral',
    topic: 'default categories and tags cannot be edited or deleted'
  }
];
fs.writeFileSync('D:/Projects/finance-apps-directory/data-site/opinions-raw/vento.json', JSON.stringify(data, null, 2) + '\n');
console.log('written', data.length);
