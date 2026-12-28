import { registry } from "@web/core/registry";
import { FormController } from "@web/views/form/form_controller";
import { formView } from "@web/views/form/form_view";

class EstateFormController extends FormController {
    static template = "estate.PropertyFormView";

    onWillLoadRoot(config) {
        super.onWillLoadRoot(config);
        if (!this.env.inDialog) {
            config.mode = this.props.readonly || config.resId ? "readonly" : "edit";
        }
    }

    edit() {
        return this.model.root.switchMode("edit");
    }

    async save(params) {
        const saved = await super.save(params);
        if (saved && !this.model.root.isNew && !this.env.inDialog) {
            await this.model.root.switchMode("readonly");
        }
        return saved;
    }

    async discard() {
        const isNew = this.model.root.isNew;
        await super.discard();
        if (!isNew && !this.env.inDialog) {
            await this.model.root.switchMode("readonly");
        }
    }
}

registry.category("views").add("estate_property_form", {
    ...formView,
    Controller: EstateFormController,
});
