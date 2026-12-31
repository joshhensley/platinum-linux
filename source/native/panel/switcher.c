#include <gdk/gdkx.h>
#include <libxfce4panel/libxfce4panel.h>
#define WNCK_I_KNOW_THIS_IS_UNSTABLE
#include <libwnck/libwnck.h>

typedef struct {
    XfcePanelPlugin *plugin;
    GtkWidget *button;
    GtkWidget *label;
    WnckHandle *handle;
    WnckScreen *screen;
} Switcher;

static gboolean
task_window(WnckWindow *window)
{
    if (!window || wnck_window_is_skip_tasklist(window))
        return FALSE;
    WnckWindowType type = wnck_window_get_window_type(window);
    return type == WNCK_WINDOW_NORMAL || type == WNCK_WINDOW_DIALOG;
}

static void
update_label(Switcher *switcher)
{
    WnckWindow *window = wnck_screen_get_active_window(switcher->screen);
    const gchar *name = "Desktop";
    if (task_window(window) && !wnck_screen_get_showing_desktop(switcher->screen)) {
        WnckClassGroup *group = wnck_window_get_class_group(window);
        name = group ? wnck_class_group_get_name(group) : NULL;
        if (!name || !*name)
            name = wnck_window_get_name(window);
    }
    gtk_label_set_text(GTK_LABEL(switcher->label), name);
    gtk_widget_set_tooltip_text(switcher->button, "Switch windows or show the desktop");
    atk_object_set_name(gtk_widget_get_accessible(switcher->button), name);
    atk_object_set_description(gtk_widget_get_accessible(switcher->button),
                               "Switch windows or show the desktop");
}

static void
focus_changed(WnckScreen *screen, WnckWindow *old_window, Switcher *switcher)
{
    (void)screen;
    (void)old_window;
    update_label(switcher);
}

static void
desktop_changed(WnckScreen *screen, Switcher *switcher)
{
    (void)screen;
    update_label(switcher);
}

static void
activate_window(GtkMenuItem *item, Switcher *switcher)
{
    Window xid = (Window)GPOINTER_TO_SIZE(g_object_get_data(G_OBJECT(item), "window-id"));
    WnckWindow *window = wnck_handle_get_window(switcher->handle, xid);
    if (!task_window(window))
        return;

    guint32 time = gtk_get_current_event_time();
    WnckWorkspace *workspace = wnck_window_get_workspace(window);
    if (workspace && workspace != wnck_screen_get_active_workspace(switcher->screen))
        wnck_workspace_activate(workspace, time);
    wnck_window_activate(window, time);
}

static void
show_desktop(GtkMenuItem *item, Switcher *switcher)
{
    (void)item;
    wnck_screen_toggle_showing_desktop(switcher->screen,
                                       !wnck_screen_get_showing_desktop(switcher->screen));
}

static void
open_menu(GtkButton *button, Switcher *switcher)
{
    (void)button;
    GtkWidget *menu = gtk_menu_new();
    gtk_menu_attach_to_widget(GTK_MENU(menu), switcher->button, NULL);
    GtkWidget *desktop = gtk_menu_item_new_with_label(
        wnck_screen_get_showing_desktop(switcher->screen) ? "Show Windows" : "Show Desktop");
    gtk_menu_shell_append(GTK_MENU_SHELL(menu), desktop);
    g_signal_connect(desktop, "activate", G_CALLBACK(show_desktop), switcher);
    WnckWindow *active = wnck_screen_get_active_window(switcher->screen);
    GList *windows = wnck_screen_get_windows_stacked(switcher->screen);
    for (GList *entry = g_list_last(windows); entry; entry = entry->prev) {
        WnckWindow *window = entry->data;
        if (!task_window(window))
            continue;
        const gchar *title = wnck_window_get_name(window);
        gchar *name = g_strdup_printf("%s%s", window == active ? "✓ " : "", title);
        GtkWidget *item = gtk_menu_item_new_with_label(name);
        GtkWidget *label = gtk_bin_get_child(GTK_BIN(item));
        gtk_label_set_max_width_chars(GTK_LABEL(label), 48);
        gtk_label_set_ellipsize(GTK_LABEL(label), PANGO_ELLIPSIZE_MIDDLE);
        gtk_widget_set_tooltip_text(item, title);
        g_free(name);
        g_object_set_data(G_OBJECT(item), "window-id", GSIZE_TO_POINTER(wnck_window_get_xid(window)));
        g_signal_connect(item, "activate", G_CALLBACK(activate_window), switcher);
        gtk_menu_shell_append(GTK_MENU_SHELL(menu), item);
    }
    g_signal_connect(menu, "selection-done", G_CALLBACK(gtk_widget_destroy), NULL);
    gtk_widget_show_all(menu);
    xfce_panel_plugin_popup_menu(switcher->plugin, GTK_MENU(menu), switcher->button, NULL);
}

static void
release_switcher(gpointer data)
{
    Switcher *switcher = data;
    g_signal_handlers_disconnect_by_data(switcher->screen, switcher);
    g_object_unref(switcher->handle);
    g_free(switcher);
}

static void
construct(XfcePanelPlugin *plugin)
{
    if (!GDK_IS_X11_DISPLAY(gtk_widget_get_display(GTK_WIDGET(plugin))))
        return;
    Switcher *switcher = g_new0(Switcher, 1);
    switcher->plugin = plugin;
    switcher->handle = wnck_handle_new(WNCK_CLIENT_TYPE_PAGER);
    switcher->screen = wnck_handle_get_default_screen(switcher->handle);
    switcher->button = gtk_button_new();
    gtk_widget_set_name(switcher->button, "windowmenu-button");
    switcher->label = gtk_label_new(NULL);
    gtk_label_set_max_width_chars(GTK_LABEL(switcher->label), 14);
    gtk_label_set_ellipsize(GTK_LABEL(switcher->label), PANGO_ELLIPSIZE_END);
    gtk_container_add(GTK_CONTAINER(switcher->button), switcher->label);
    gtk_container_add(GTK_CONTAINER(plugin), switcher->button);
    xfce_panel_plugin_add_action_widget(plugin, switcher->button);
    g_object_set_data_full(G_OBJECT(plugin), "platinum-switcher", switcher, release_switcher);
    g_signal_connect(switcher->button, "clicked", G_CALLBACK(open_menu), switcher);
    g_signal_connect(switcher->screen, "active-window-changed", G_CALLBACK(focus_changed), switcher);
    g_signal_connect(switcher->screen, "showing-desktop-changed", G_CALLBACK(desktop_changed), switcher);
    wnck_screen_force_update(switcher->screen);
    update_label(switcher);
    gtk_widget_show_all(switcher->button);
}
XFCE_PANEL_PLUGIN_REGISTER(construct)
