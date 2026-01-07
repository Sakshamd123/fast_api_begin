from fastapi import FastAPI, Path, HTTPException, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, computed_field
from typing import Annotated, Literal , Optional
import json
import os

app = FastAPI()

# -------------------- Pydantic Model --------------------

class Patient(BaseModel):
    id: Annotated[
        str,
        Field(..., description="ID of the patient", examples=["P001"])
    ]
    name: Annotated[
        str,
        Field(..., description="Name of the patient")
    ]
    city: Annotated[
        str,
        Field(..., description="City where the patient lives")
    ]
    age: Annotated[
        int,
        Field(..., gt=0, lt=120, description="Age of the patient")
    ]
    gender: Annotated[
        Literal["male", "female", "others"],
        Field(..., description="Gender of the patient")
    ]
    height: Annotated[
        float,
        Field(..., gt=0, description="Height of the patient in meters")
    ]
    weight: Annotated[
        float,
        Field(..., gt=0, description="Weight of the patient in kilograms")
    ]

    @computed_field
    @property
    def bmi(self) -> float:
        return self.weight / (self.height ** 2)

    @computed_field
    @property
    def verdict(self) -> str:
        if self.bmi < 18.5:
            return "Underweight"
        elif self.bmi < 25:
            return "Normal"
        elif self.bmi < 30:
            return "Overweight"
        else:
            return "Obese"
class PatientUpdate(BaseModel):
    name: Annotated[Optional[str], Field(default=None)]
    city: Annotated[Optional[str], Field(default=None)]
    age: Annotated[Optional[int], Field(default=None, gt=0)]
    gender: Annotated[Optional[Literal['male', 'female']], Field(default=None)]
    height: Annotated[Optional[float], Field(default=None, gt=0)]
    weight: Annotated[Optional[float], Field(default=None, gt=0)]

# -------------------- File Handling --------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FILE_PATH = os.path.join(BASE_DIR, "patients.json")

def load_data():
    with open(FILE_PATH, "r") as f:
        return json.load(f)

def save_data(data):
    with open(FILE_PATH, "w") as f:
        json.dump(data, f, indent=2)

# -------------------- Routes --------------------

@app.get("/")
def hello():
    return {"message": "patientmanagement"}

@app.get("/view")
def view():
    return load_data()

@app.get("/patient/{patient_id}")
def view_patient(patient_id: str):
    data = load_data()
    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code=404, detail="patient not found")

@app.get("/sort")
def sort_patients(
    sort_by: str = Query(
        ...,
        description="Sort on the basis of height, weight or bmi"
    ),
    order: str = Query(
        "asc",
        description="Sort in asc or desc order"
    )
):
    valid_fields = ["height", "weight", "bmi"]

    if sort_by not in valid_fields:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid field. Select from {valid_fields}"
        )

    if order not in ["asc", "desc"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid order. Select between asc and desc"
        )

    data = load_data()
    sort_order = True if order == "desc" else False

    sorted_data = sorted(
        data.items(),
        key=lambda item: item[1].get(sort_by, 0),
        reverse=sort_order
    )

    return dict(sorted_data)

@app.post("/create")
def create_patient(patient: Patient):
    data = load_data()

    if patient.id in data:
        raise HTTPException(status_code=400, detail="patient already exists")

    data[patient.id] = patient.model_dump(exclude=["id"])
    save_data(data)

    return JSONResponse(
        status_code=201,
        content={"message": "patient created successfully"}
    )

#update and delete 
@app.put('/edit/{patient_id}')
def update_patient(patient_id:str , patient_update:PatientUpdate):
    data=load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404 ,detail='patient not found')
    
    exist_info=data[patient_id]
    updated_info=patient_update.model_dump(exclude_unset=True)

    for key,value in updated_info.items():
        exist_info[key]=value
    exist_info['id']=patient_id
    new_obj=Patient(**exist_info)
    exist_info=new_obj.model_dump(exclude='id')

    data[patient_id]=exist_info
    save_data(data)
    return JSONResponse(status_code=200 ,content='success')

@app.delete('/delete/{patient_id}')
def delete_patient(patient_id:str):
    data=load_data()

    if patient_id not in data:
        raise HTTPException(status_code=400 , detail='not found')
    
    del data[patient_id]
    save_data(data)
    return JSONResponse(status_code=200 , content='success')

