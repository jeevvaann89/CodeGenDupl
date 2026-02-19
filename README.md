#CodeGen


pytest --alluredir=allure-results

allure serve

npm install --global har-to-k6
npx har-to-k6 network_log.har -o my-k6-script.js