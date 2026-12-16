from lxml import etree

from odoo.exceptions import UserError
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestConversationView(TransactionCase):
    def test_view_registered(self):
        info = self.env["ir.ui.view"].get_view_info()
        self.assertIn("conversation", info)
        self.assertTrue(info["conversation"]["multi_record"])

    def test_default_view_for_compatible_models(self):
        self.assertIn("res.partner", self.env)
        for model in ("res.partner", "sale.order", "account.move", "project.task"):
            if model not in self.env:
                continue
            with self.subTest(model=model):
                result = self.env[model].get_views([(False, "conversation")])
                arch = etree.fromstring(result["views"]["conversation"]["arch"])
                self.assertEqual(arch.tag, "conversation")
                self.assertIn("display_name", arch.xpath("./field/@name"))
                self.assertIn("display_name", result["models"][model]["fields"])
                self.assertEqual(arch.get("has_activities"),
                                 "1" if "activity_ids" in self.env[model]._fields else "0")

    def test_explicit_view_keeps_configuration(self):
        view = self.env["ir.ui.view"].create({
            "name": "Conversation test",
            "model": "res.partner",
            "arch": '<conversation><field name="email"/></conversation>',
            "type": "conversation",
        })
        result = self.env["res.partner"].get_view(view.id, "conversation")
        arch = etree.fromstring(result["arch"])
        self.assertIn("email", arch.xpath("./field/@name"))
        self.assertIn("display_name", arch.xpath("./field/@name"))

    def test_action_composes_view_modes(self):
        action = self.env["ir.actions.act_window"].create({
            "name": "Partners conversation test",
            "res_model": "res.partner",
            "view_mode": "list,form,conversation",
        })
        self.env["ir.actions.act_window.view"].create({
            "act_window_id": action.id,
            "view_mode": "conversation",
            "sequence": 30,
        })
        self.assertIn((False, "conversation"), action.views)
        self.assertIn((False, "list"), action.views)

    def test_model_without_chatter_is_rejected(self):
        with self.assertRaises(UserError):
            self.env["res.currency"].get_view(view_type="conversation")

    def test_standard_chatter_messages_remain_record_specific(self):
        a, b = self.env["res.partner"].create([
            {"name": "Conversation A"}, {"name": "Conversation B"},
        ])
        message = a.message_post(body="Conversation test note", subtype_xmlid="mail.mt_note")
        self.assertIn(message, a.message_ids)
        self.assertNotIn(message, b.message_ids)
