import { registry } from "@web/core/registry";
import { RelationalModel } from "@web/model/relational_model/relational_model";
import { ConversationController } from "./conversation_controller";

export const conversationView = {
    type: "conversation",
    Controller: ConversationController,
    Model: RelationalModel,
    props: (genericProps, view) => ({
        ...genericProps,
        Model: view.Model,
        useSampleModel: false,
    }),
};

registry.category("views").add("conversation", conversationView);
