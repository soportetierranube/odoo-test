from lxml import etree

from odoo import _, api, models
from odoo.exceptions import UserError


class Base(models.AbstractModel):
    _inherit = "base"

    @api.model
    def _get_default_conversation_view(self):
        return etree.Element("conversation", string=self._description)

    @api.model
    def _get_view(self, view_id=None, view_type="form", **options):
        arch, view = super()._get_view(view_id, view_type, **options)
        if view_type != "conversation":
            return arch, view
        if "message_ids" not in self._fields or not hasattr(self, "message_post"):
            raise UserError(_("Conversation requires a model with a chatter."))
        # The renderer always needs the record label. XML can add optional
        # fields; do not require application-specific views.
        declared = {node.get("name") for node in arch.findall("field")}
        for name in ("display_name", "message_needaction_counter"):
            if name in self._fields and name not in declared:
                etree.SubElement(arch, "field", name=name)
        arch.set("has_activities", "1" if "activity_ids" in self._fields else "0")
        return arch, view

    @api.model
    def _get_view_fields(self, view_type, models):
        if view_type == "conversation":
            return super()._get_view_fields("list", models)
        return super()._get_view_fields(view_type, models)
