from odoo import fields, models


class IrUiView(models.Model):
    _inherit = "ir.ui.view"

    type = fields.Selection(
        selection_add=[("conversation", "Conversation")],
        ondelete={"conversation": "cascade"},
    )

    def _get_view_info(self):
        return {
            **super()._get_view_info(),
            "conversation": {"icon": "fa fa-comments-o", "multi_record": True},
        }


class IrActionsActWindowView(models.Model):
    _inherit = "ir.actions.act_window.view"

    view_mode = fields.Selection(
        selection_add=[("conversation", "Conversation")],
        ondelete={"conversation": "cascade"},
    )
