export default {
  name: "My tests",
  output: "./allure-report",
  historyPath: "./allure-history/history.jsonl",
  plugins: {
    awesome: {
      options: {
        reportName: "My tests",
      },
    },
  },
};