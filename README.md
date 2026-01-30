# covered test cases
1. Lead Module - Add Lead without exchange,Add lead with exchange, add Call log, Add Booking with booking amount
2. Stock Module - Add Chassis , Bulk Upload via downloading runtime template and preparing data
3. Master Module - Update Target Master
4. User Module - Add User

# to see allure reports
1. Install allure packae in your operating system then try to run this command:
`python -m pytest --alluredir allure-results` and `allure serve allure-results`

# project setup
1. Run this command for creating virtual env folder `python3 -m venv env`
2. activate env  `source env/bin/activate`
3. Run the following command for installing all dependencies `pip install -r requirements.txt`
4. copy .envExample file and rename it as .env