import { expect, test } from "@odoo/hoot";
import { contains, defineModels, fields, models, mountView } from "@web/../tests/web_test_helpers";

class EstateTestProperty extends models.Model {
    _name = "estate.test.property";

    name = fields.Char();
    _records = [{ id: 1, name: "Original" }];
}

defineModels([EstateTestProperty]);

const arch = `<form js_class="estate_property_form"><field name="name"/></form>`;

test("existing properties open read-only and can be edited or discarded", async () => {
    await mountView({ type: "form", resModel: "estate.test.property", resId: 1, arch });

    expect(".o_form_button_create").toHaveText("Create");
    expect(".o_field_widget[name=name] input").toHaveCount(0);
    await contains(".o_estate_form_button_edit").click();
    await contains(".o_field_widget[name=name] input").edit("Changed");
    await contains(".o_form_button_cancel").click();
    expect(".o_field_widget[name=name] input").toHaveCount(0);
    expect(".o_field_widget[name=name]").toHaveText("Original");

    await contains(".o_estate_form_button_edit").click();
    await contains(".o_field_widget[name=name] input").edit("Saved");
    await contains(".o_form_button_save").click();
    expect(".o_field_widget[name=name] input").toHaveCount(0);
    expect(".o_field_widget[name=name]").toHaveText("Saved");
});

test("Create opens an editable new property and returns to read-only after saving", async () => {
    await mountView({ type: "form", resModel: "estate.test.property", resId: 1, arch });

    await contains(".o_form_button_create").click();
    await contains(".o_field_widget[name=name] input").edit("New property");
    await contains(".o_form_button_save").click();
    expect(".o_field_widget[name=name] input").toHaveCount(0);
    expect(".o_field_widget[name=name]").toHaveText("New property");
    expect(".o_estate_form_button_edit").toHaveCount(1);
});
