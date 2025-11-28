from gmed_api import GMedAPI  # or whatever you name the file

client = GMedAPI(
    practice_id="YOUR_PRACTICE_ID",
    username="YOUR_USERNAME",
    password="YOUR_PASSWORD",
)

# 1) Search for a patient
patients = client.search_patients(last_name="Doe", dob="1980-01-01")

# 2) Pull meds for a specific patient
patient_id = "123456"
meds = client.clinical(patient_id, "medications")

# 3) Get a CCDA
ccda = client.full_ccda(patient_id)

