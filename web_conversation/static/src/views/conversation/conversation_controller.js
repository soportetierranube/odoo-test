import { Component, useState } from "@odoo/owl";
import { Chatter } from "@mail/chatter/web_portal/chatter";
import { useService } from "@web/core/utils/hooks";
import { useModelWithSampleData } from "@web/model/model";
import { makeActiveField } from "@web/model/relational_model/utils";
import { Layout } from "@web/search/layout";
import { usePager } from "@web/search/pager_hook";
import { SearchBar } from "@web/search/search_bar/search_bar";
import { standardViewProps } from "@web/views/standard_view_props";
import { stringToOrderBy } from "@web/search/utils/order_by";

export class ConversationController extends Component {
    static template = "web_conversation.ConversationView";
    static components = { Layout, SearchBar, Chatter };
    static props = { ...standardViewProps, Model: Function };

    setup() {
        this.action = useService("action");
        this.state = useState({ selectedId: false, sidebar: true, width: 320 });
        this.fieldNames = [...new Set(
            [...this.props.arch.querySelectorAll("field")].map((node) => node.getAttribute("name"))
        )].filter((name) => this.props.fields[name] &&
            !["one2many", "many2many", "binary", "html", "properties"].includes(this.props.fields[name].type));
        const activeFields = Object.fromEntries(this.fieldNames.map((name) => [
            name, makeActiveField({ readonly: true }),
        ]));
        this.model = useState(useModelWithSampleData(this.props.Model, {
            config: {
                resModel: this.props.resModel,
                fields: this.props.fields,
                activeFields,
                fieldsToAggregate: [],
                openGroupsByDefault: false,
            },
            limit: Number(this.props.arch.getAttribute("limit")) || this.props.limit || 40,
            defaultOrderBy: stringToOrderBy(this.props.arch.getAttribute("default_order")),
        }));
        usePager(() => {
            const root = this.model.root;
            return {
                offset: root.offset,
                limit: root.limit,
                total: root.count,
                onUpdate: ({ offset, limit }) => root.load({ offset, limit }),
                updateTotal: !root.isGrouped && root.hasLimitedCount ? () => root.fetchCount() : undefined,
            };
        });
    }

    get selectedRecord() {
        const records = this.model.root.records;
        return records.find((record) => record.resId === this.state.selectedId) || records[0];
    }

    get optionalFields() {
        return this.fieldNames.filter((name) => !["display_name", "message_needaction_counter"].includes(name));
    }

    get hasActivities() {
        return this.props.arch.getAttribute("has_activities") === "1";
    }

    select(record) {
        this.state.selectedId = record.resId;
    }

    format(record, name) {
        const value = record.data[name];
        const field = this.props.fields[name];
        if (value === false || value === null || value === undefined) {
            return "";
        }
        if (field.type === "many2one") {
            return value.display_name || value.data?.display_name || "";
        }
        if (field.type === "selection") {
            return field.selection?.find(([key]) => key === value)?.[1] || String(value);
        }
        if (typeof value === "object") {
            return typeof value.toISODate === "function" ? value.toISODate() : "";
        }
        return String(value);
    }

    async openRecord() {
        const record = this.selectedRecord;
        if (!record) {
            return;
        }
        if (this.props.selectRecord) {
            return this.props.selectRecord(record.resId, { activeIds: this.model.root.records.map((r) => r.resId) });
        }
        return this.action.doAction({
            type: "ir.actions.act_window",
            res_model: this.props.resModel,
            res_id: record.resId,
            views: [[false, "form"]],
            target: "current",
            context: this.props.context,
        });
    }

    resizeSidebar(event) {
        this.state.width = Number(event.target.value);
    }
}
