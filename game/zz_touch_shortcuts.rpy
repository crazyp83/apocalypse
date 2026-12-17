# Touch access to the keyboard-only menus (C, I, B, T). Touch variant only.
screen quick_menu():
    variant "touch"

    zorder 100

    hbox:
        style_prefix "quick"

        xalign 0.5
        yalign 1.0

        textbutton _("Back") action Rollback()
        textbutton _("Skip") action Skip() alternate Skip(fast=True, confirm=True)
        textbutton _("Auto") action Preference("auto-forward", "toggle")
        textbutton _("Menu") action ShowMenu()
        textbutton _("More") action ToggleScreen("touch_shortcuts")

screen touch_shortcuts():
    variant "touch"

    zorder 101
    modal True

    vbox:
        style_prefix "quick"
        xalign 0.5
        yalign 1.0
        yoffset -80

        textbutton _("Gallery") action [Hide("touch_shortcuts"), Function(show_gallery_menu)]
        textbutton _("Inventory") action [Hide("touch_shortcuts"), Function(show_inventory_menu)]
        textbutton _("Sounds") action [Hide("touch_shortcuts"), Function(show_mccumsound_menu)]
        textbutton _("Tips") action [Hide("touch_shortcuts"), Function(show_tipsmenu_menu)]
        textbutton _("Close") action Hide("touch_shortcuts")
