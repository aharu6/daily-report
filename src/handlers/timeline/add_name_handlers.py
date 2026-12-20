import json
from storage import storage, parse_json_value
from .dropdown_handlers import DropdownHandlers
class AddNameHandlers:
    @staticmethod
    def add_name(e, phNameList, name_field, page, phName, dialog):
        new_name = name_field.value.strip()
        delspace1=new_name.replace("　","")
        delspace2=delspace1.replace(" ","")
        phName_List = (
            parse_json_value(phNameList) if isinstance(phNameList, str) else phNameList
            )
        if not isinstance(phName_List, list):
            phName_List = []

        if delspace2:
            phName_List.append({"name": delspace2})
            storage.set("phName", phName_List)
            name_field.value = ""
            DropdownHandlers.update_dropdown(phName, phName_List, page)
            page.pop_dialog()  # Flet 1.x
