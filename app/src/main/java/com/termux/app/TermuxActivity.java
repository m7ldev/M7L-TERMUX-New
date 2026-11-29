package com.termux.app;

import android.annotation.SuppressLint;
import android.app.AlertDialog;
import android.content.ActivityNotFoundException;
import android.content.BroadcastReceiver;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.content.ServiceConnection;
import android.net.Uri;
import android.os.Bundle;
import android.os.IBinder;
import android.view.ContextMenu;
import android.view.ContextMenu.ContextMenuInfo;
import android.view.Gravity;
import android.view.Menu;
import android.view.MenuItem;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowManager;
import android.widget.EditText;
import android.widget.ImageButton;
import android.widget.ListView;
import android.widget.RelativeLayout;
import android.widget.Toast;

import com.termux.R;
import com.termux.app.api.file.FileReceiverActivity;
import com.termux.app.terminal.TermuxActivityRootView;
import com.termux.app.terminal.TermuxTerminalSessionActivityClient;
import com.termux.app.terminal.io.TermuxTerminalExtraKeys;
import com.termux.shared.activities.ReportActivity;
import com.termux.shared.activity.ActivityUtils;
import com.termux.shared.activity.media.AppCompatActivityUtils;
import com.termux.shared.data.IntentUtils;
import com.termux.shared.android.PermissionUtils;
import com.termux.shared.data.DataUtils;
import com.termux.shared.termux.TermuxConstants;
import com.termux.shared.termux.TermuxConstants.TERMUX_APP.TERMUX_ACTIVITY;
import com.termux.app.activities.HelpActivity;
import com.termux.app.activities.SettingsActivity;
import com.termux.shared.termux.crash.TermuxCrashUtils;
import com.termux.shared.termux.settings.preferences.TermuxAppSharedPreferences;
import com.termux.app.terminal.TermuxSessionsListViewController;
import com.termux.app.terminal.io.TerminalToolbarViewPager;
import com.termux.app.terminal.TermuxTerminalViewClient;
import com.termux.shared.termux.extrakeys.ExtraKeysView;
import com.termux.shared.termux.interact.TextInputDialogUtils;
import com.termux.shared.logger.Logger;
import com.termux.shared.termux.TermuxUtils;
import com.termux.shared.termux.settings.properties.TermuxAppSharedProperties;
import com.termux.shared.termux.theme.TermuxThemeUtils;
import com.termux.shared.theme.NightMode;
import com.termux.shared.view.ViewUtils;
import com.termux.terminal.TerminalSession;
import com.termux.terminal.TerminalSessionClient;
import com.termux.view.TerminalView;
import com.termux.view.TerminalViewClient;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.appcompat.app.AppCompatActivity;
import androidx.drawerlayout.widget.DrawerLayout;
import androidx.viewpager.widget.ViewPager;

import java.util.Arrays;

/**
 * A terminal emulator activity.
 * <p/>
 * See
 * <ul>
 * <li>http://www.mongrel-phones.com.au/default/how_to_make_a_local_service_and_bind_to_it_in_android</li>
 * <li>https://code.google.com/p/android/issues/detail?id=6426</li>
 * </ul>
 * about memory leaks.
 */
public final class TermuxActivity extends AppCompatActivity implements ServiceConnection {

    /**
     * The connection to the {@link TermuxService}. Requested in {@link #onCreate(Bundle)} with a call to
     * {@link #bindService(Intent, ServiceConnection, int)}, and obtained and stored in
     * {@link #onServiceConnected(ComponentName, IBinder)}.
     */
    TermuxService mTermuxService;

    /**
     * The {@link TerminalView} shown in  {@link TermuxActivity} that displays the terminal.
     */
    TerminalView mTerminalView;

    /**
     *  The {@link TerminalViewClient} interface implementation to allow for communication between
     *  {@link TerminalView} and {@link TermuxActivity}.
     */
    TermuxTerminalViewClient mTermuxTerminalViewClient;

    /**
     *  The {@link TerminalSessionClient} interface implementation to allow for communication between
     *  {@link TerminalSession} and {@link TermuxActivity}.
     */
    TermuxTerminalSessionActivityClient mTermuxTerminalSessionActivityClient;

    /**
     * Termux app shared preferences manager.
     */
    private TermuxAppSharedPreferences mPreferences;

    /**
     * Termux app SharedProperties loaded from termux.properties
     */
    private TermuxAppSharedProperties mProperties;

    /**
     * The root view of the {@link TermuxActivity}.
     */
    TermuxActivityRootView mTermuxActivityRootView;

    /**
     * The space at the bottom of {@link @mTermuxActivityRootView} of the {@link TermuxActivity}.
     */
    View mTermuxActivityBottomSpaceView;

    /**
     * The terminal extra keys view.
     */
    ExtraKeysView mExtraKeysView;

    /**
     * The client for the {@link #mExtraKeysView}.
     */
    TermuxTerminalExtraKeys mTermuxTerminalExtraKeys;

    /**
     * The termux sessions list controller.
     */
    TermuxSessionsListViewController mTermuxSessionListViewController;

    /**
     * The {@link TermuxActivity} broadcast receiver for various things like terminal style configuration changes.
     */
    private final BroadcastReceiver mTermuxActivityBroadcastReceiver = new TermuxActivityBroadcastReceiver();

    /**
     * The last toast shown, used cancel current toast before showing new in {@link #showToast(String, boolean)}.
     */
    Toast mLastToast;

    /**
     * If between onResume() and onStop(). Note that only one session is in the foreground of the terminal view at the
     * time, so if the session causing a change is not in the foreground it should probably be treated as background.
     */
    private boolean mIsVisible;

    /**
     * If onResume() was called after onCreate().
     */
    private boolean mIsOnResumeAfterOnCreate = false;

    /**
     * If activity was restarted like due to call to {@link #recreate()} after receiving
     * {@link TERMUX_ACTIVITY#ACTION_RELOAD_STYLE}, system dark night mode was changed or activity
     * was killed by android.
     */
    private boolean mIsActivityRecreated = false;

    /**
     * The {@link TermuxActivity} is in an invalid state and must not be run.
     */
    private boolean mIsInvalidState;

    private int mNavBarHeight;

    private float mTerminalToolbarDefaultHeight;


    private static final int CONTEXT_MENU_SELECT_URL_ID = 0;
    private static final int CONTEXT_MENU_SHARE_TRANSCRIPT_ID = 1;
    private static final int CONTEXT_MENU_SHARE_SELECTED_TEXT = 10;
    private static final int CONTEXT_MENU_AUTOFILL_USERNAME = 11;
    private static final int CONTEXT_MENU_AUTOFILL_PASSWORD = 2;
    private static final int CONTEXT_MENU_RESET_TERMINAL_ID = 3;
    private static final int CONTEXT_MENU_KILL_PROCESS_ID = 4;
    private static final int CONTEXT_MENU_STYLING_ID = 5;
    private static final int CONTEXT_MENU_TOGGLE_KEEP_SCREEN_ON = 6;
    private static final int CONTEXT_MENU_HELP_ID = 7;
    private static final int CONTEXT_MENU_SETTINGS_ID = 8;
    private static final int CONTEXT_MENU_REPORT_ID = 9;

    private static final String ARG_TERMINAL_TOOLBAR_TEXT_INPUT = "terminal_toolbar_text_input";
    private static final String ARG_ACTIVITY_RECREATED = "activity_recreated";

    private static final String LOG_TAG = "TermuxActivity";

    @Override
    public void onCreate(Bundle savedInstanceState) {
        Logger.logDebug(LOG_TAG, "onCreate");
        mIsOnResumeAfterOnCreate = true;

        if (savedInstanceState != null)
            mIsActivityRecreated = savedInstanceState.getBoolean(ARG_ACTIVITY_RECREATED, false);

        // Delete ReportInfo serialized object files from cache older than 14 days
        ReportActivity.deleteReportInfoFilesOlderThanXDays(this, 14, false);

        // Load Termux app SharedProperties from disk
        mProperties = TermuxAppSharedProperties.getProperties();
        reloadProperties();

        setActivityTheme();

        super.onCreate(savedInstanceState);

        setContentView(R.layout.activity_termux);
        setupM7LBanner();
        setupM7LTabs();

        // Load termux shared preferences
        // This will also fail if TermuxConstants.TERMUX_PACKAGE_NAME does not equal applicationId
        mPreferences = TermuxAppSharedPreferences.build(this, true);
        if (mPreferences == null) {
            // An AlertDialog should have shown to kill the app, so we don't continue running activity code
            mIsInvalidState = true;
            return;
        }

        setMargins();

        mTermuxActivityRootView = findViewById(R.id.activity_termux_root_view);
        mTermuxActivityRootView.setActivity(this);
        mTermuxActivityBottomSpaceView = findViewById(R.id.activity_termux_bottom_space_view);
        mTermuxActivityRootView.setOnApplyWindowInsetsListener(new TermuxActivityRootView.WindowInsetsListener());

        View content = findViewById(android.R.id.content);
        content.setOnApplyWindowInsetsListener((v, insets) -> {
            mNavBarHeight = insets.getSystemWindowInsetBottom();
            return insets;
        });

        if (mProperties.isUsingFullScreen()) {
            getWindow().addFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN);
        }

        setTermuxTerminalViewAndClients();

        setTerminalToolbarView(savedInstanceState);

        setSettingsButtonView();

        setNewSessionButtonView();

        setToggleKeyboardView();

        registerForContextMenu(mTerminalView);

        FileReceiverActivity.updateFileReceiverActivityComponentsState(this);

        try {
            // Start the {@link TermuxService} and make it run regardless of who is bound to it
            Intent serviceIntent = new Intent(this, TermuxService.class);
            startService(serviceIntent);

            // Attempt to bind to the service, this will call the {@link #onServiceConnected(ComponentName, IBinder)}
            // callback if it succeeds.
            if (!bindService(serviceIntent, this, 0))
                throw new RuntimeException("bindService() failed");
        } catch (Exception e) {
            Logger.logStackTraceWithMessage(LOG_TAG,"TermuxActivity failed to start TermuxService", e);
            Logger.showToast(this,
                getString(e.getMessage() != null && e.getMessage().contains("app is in background") ?
                    R.string.error_termux_service_start_failed_bg : R.string.error_termux_service_start_failed_general),
                true);
            mIsInvalidState = true;
            return;
        }

        // Send the {@link TermuxConstants#BROADCAST_TERMUX_OPENED} broadcast to notify apps that Termux
        // app has been opened.
        TermuxUtils.sendTermuxOpenedBroadcast(this);
    }

    @Override
    public void onStart() {
        super.onStart();

        Logger.logDebug(LOG_TAG, "onStart");

        if (mIsInvalidState) return;

        mIsVisible = true;

        if (mTermuxTerminalSessionActivityClient != null)
            mTermuxTerminalSessionActivityClient.onStart();

        if (mTermuxTerminalViewClient != null)
            mTermuxTerminalViewClient.onStart();

        if (mPreferences.isTerminalMarginAdjustmentEnabled())
            addTermuxActivityRootViewGlobalLayoutListener();

        registerTermuxActivityBroadcastReceiver();
    }

    @Override
    public void onResume() {
        super.onResume();
        m7lUpdateRootUi();
        m7lProgStart();

        Logger.logVerbose(LOG_TAG, "onResume");

        if (mIsInvalidState) return;

        if (mTermuxTerminalSessionActivityClient != null)
            mTermuxTerminalSessionActivityClient.onResume();

        if (mTermuxTerminalViewClient != null)
            mTermuxTerminalViewClient.onResume();

        // Check if a crash happened on last run of the app or if a plugin crashed and show a
        // notification with the crash details if it did
        TermuxCrashUtils.notifyAppCrashFromCrashLogFile(this, LOG_TAG);

        mIsOnResumeAfterOnCreate = false;
    }

    @Override
    protected void onStop() {
        super.onStop();

        Logger.logDebug(LOG_TAG, "onStop");

        if (mIsInvalidState) return;

        mIsVisible = false;

        if (mTermuxTerminalSessionActivityClient != null)
            mTermuxTerminalSessionActivityClient.onStop();

        if (mTermuxTerminalViewClient != null)
            mTermuxTerminalViewClient.onStop();

        removeTermuxActivityRootViewGlobalLayoutListener();

        unregisterTermuxActivityBroadcastReceiver();
        getDrawer().closeDrawers();
    }

    @Override
    public void onDestroy() {
        super.onDestroy();

        Logger.logDebug(LOG_TAG, "onDestroy");

        if (mIsInvalidState) return;

        if (mTermuxService != null) {
            // Do not leave service and session clients with references to activity.
            mTermuxService.unsetTermuxTerminalSessionClient();
            mTermuxService = null;
        }

        try {
            unbindService(this);
        } catch (Exception e) {
            // ignore.
        }
    }

    @Override
    public void onSaveInstanceState(@NonNull Bundle savedInstanceState) {
        Logger.logVerbose(LOG_TAG, "onSaveInstanceState");

        super.onSaveInstanceState(savedInstanceState);
        saveTerminalToolbarTextInput(savedInstanceState);
        savedInstanceState.putBoolean(ARG_ACTIVITY_RECREATED, true);
    }





    /**
     * Part of the {@link ServiceConnection} interface. The service is bound with
     * {@link #bindService(Intent, ServiceConnection, int)} in {@link #onCreate(Bundle)} which will cause a call to this
     * callback method.
     */
    @Override
    public void onServiceConnected(ComponentName componentName, IBinder service) {
        Logger.logDebug(LOG_TAG, "onServiceConnected");

        mTermuxService = ((TermuxService.LocalBinder) service).service;

        setTermuxSessionsListView();

        final Intent intent = getIntent();
        setIntent(null);

        if (mTermuxService.isTermuxSessionsEmpty()) {
            if (mIsVisible) {
                TermuxInstaller.setupBootstrapIfNeeded(TermuxActivity.this, () -> {
                    if (mTermuxService == null) return; // Activity might have been destroyed.
                    try {
                        boolean launchFailsafe = false;
                        if (intent != null && intent.getExtras() != null) {
                            launchFailsafe = intent.getExtras().getBoolean(TERMUX_ACTIVITY.EXTRA_FAILSAFE_SESSION, false);
                        }
                        mTermuxTerminalSessionActivityClient.addNewSession(launchFailsafe, null);
                    } catch (WindowManager.BadTokenException e) {
                        // Activity finished - ignore.
                    }
                });
            } else {
                // The service connected while not in foreground - just bail out.
                finishActivityIfNotFinishing();
            }
        } else {
            // If termux was started from launcher "New session" shortcut and activity is recreated,
            // then the original intent will be re-delivered, resulting in a new session being re-added
            // each time.
            if (!mIsActivityRecreated && intent != null && Intent.ACTION_RUN.equals(intent.getAction())) {
                // Android 7.1 app shortcut from res/xml/shortcuts.xml.
                boolean isFailSafe = intent.getBooleanExtra(TERMUX_ACTIVITY.EXTRA_FAILSAFE_SESSION, false);
                mTermuxTerminalSessionActivityClient.addNewSession(isFailSafe, null);
            } else {
                mTermuxTerminalSessionActivityClient.setCurrentSession(mTermuxTerminalSessionActivityClient.getCurrentStoredSessionOrLast());
            }
        }

        // Update the {@link TerminalSession} and {@link TerminalEmulator} clients.
        mTermuxService.setTermuxTerminalSessionClient(mTermuxTerminalSessionActivityClient);
    }

    @Override
    public void onServiceDisconnected(ComponentName name) {
        Logger.logDebug(LOG_TAG, "onServiceDisconnected");

        // Respect being stopped from the {@link TermuxService} notification action.
        finishActivityIfNotFinishing();
    }






    private void reloadProperties() {
        mProperties.loadTermuxPropertiesFromDisk();

        if (mTermuxTerminalViewClient != null)
            mTermuxTerminalViewClient.onReloadProperties();
    }



    private void setActivityTheme() {
        // Update NightMode.APP_NIGHT_MODE
        TermuxThemeUtils.setAppNightMode(mProperties.getNightMode());

        // Set activity night mode. If NightMode.SYSTEM is set, then android will automatically
        // trigger recreation of activity when uiMode/dark mode configuration is changed so that
        // day or night theme takes affect.
        AppCompatActivityUtils.setNightMode(this, NightMode.getAppNightMode().getName(), true);
    }

    private void setMargins() {
        RelativeLayout relativeLayout = findViewById(R.id.activity_termux_root_relative_layout);
        int marginHorizontal = mProperties.getTerminalMarginHorizontal();
        int marginVertical = mProperties.getTerminalMarginVertical();
        ViewUtils.setLayoutMarginsInDp(relativeLayout, marginHorizontal, marginVertical, marginHorizontal, marginVertical);
    }



    public void addTermuxActivityRootViewGlobalLayoutListener() {
        getTermuxActivityRootView().getViewTreeObserver().addOnGlobalLayoutListener(getTermuxActivityRootView());
    }

    public void removeTermuxActivityRootViewGlobalLayoutListener() {
        if (getTermuxActivityRootView() != null)
            getTermuxActivityRootView().getViewTreeObserver().removeOnGlobalLayoutListener(getTermuxActivityRootView());
    }



    private void setTermuxTerminalViewAndClients() {
        // Set termux terminal view and session clients
        mTermuxTerminalSessionActivityClient = new TermuxTerminalSessionActivityClient(this);
        mTermuxTerminalViewClient = new TermuxTerminalViewClient(this, mTermuxTerminalSessionActivityClient);

        // Set termux terminal view
        mTerminalView = findViewById(R.id.terminal_view);
        mTerminalView.setTerminalViewClient(mTermuxTerminalViewClient);

        if (mTermuxTerminalViewClient != null)
            mTermuxTerminalViewClient.onCreate();

        if (mTermuxTerminalSessionActivityClient != null)
            mTermuxTerminalSessionActivityClient.onCreate();
    }

    private void setTermuxSessionsListView() {
        ListView termuxSessionsListView = findViewById(R.id.terminal_sessions_list);
        mTermuxSessionListViewController = new TermuxSessionsListViewController(this, mTermuxService.getTermuxSessions());
        termuxSessionsListView.setAdapter(mTermuxSessionListViewController);
        termuxSessionsListView.setOnItemClickListener(mTermuxSessionListViewController);
        termuxSessionsListView.setOnItemLongClickListener(mTermuxSessionListViewController);
    }



    private void setTerminalToolbarView(Bundle savedInstanceState) {
        mTermuxTerminalExtraKeys = new TermuxTerminalExtraKeys(this, mTerminalView,
            mTermuxTerminalViewClient, mTermuxTerminalSessionActivityClient);

        final ViewPager terminalToolbarViewPager = getTerminalToolbarViewPager();
        if (mPreferences.shouldShowTerminalToolbar()) terminalToolbarViewPager.setVisibility(View.VISIBLE);

        ViewGroup.LayoutParams layoutParams = terminalToolbarViewPager.getLayoutParams();
        mTerminalToolbarDefaultHeight = layoutParams.height;

        setTerminalToolbarHeight();

        String savedTextInput = null;
        if (savedInstanceState != null)
            savedTextInput = savedInstanceState.getString(ARG_TERMINAL_TOOLBAR_TEXT_INPUT);

        terminalToolbarViewPager.setAdapter(new TerminalToolbarViewPager.PageAdapter(this, savedTextInput));
        terminalToolbarViewPager.addOnPageChangeListener(new TerminalToolbarViewPager.OnPageChangeListener(this, terminalToolbarViewPager));
    }

    private void setTerminalToolbarHeight() {
        final ViewPager terminalToolbarViewPager = getTerminalToolbarViewPager();
        if (terminalToolbarViewPager == null) return;

        ViewGroup.LayoutParams layoutParams = terminalToolbarViewPager.getLayoutParams();
        layoutParams.height = Math.round(mTerminalToolbarDefaultHeight *
            (mTermuxTerminalExtraKeys.getExtraKeysInfo() == null ? 0 : mTermuxTerminalExtraKeys.getExtraKeysInfo().getMatrix().length) *
            mProperties.getTerminalToolbarHeightScaleFactor());
        terminalToolbarViewPager.setLayoutParams(layoutParams);
    }

    public void toggleTerminalToolbar() {
        final ViewPager terminalToolbarViewPager = getTerminalToolbarViewPager();
        if (terminalToolbarViewPager == null) return;

        final boolean showNow = mPreferences.toogleShowTerminalToolbar();
        Logger.showToast(this, (showNow ? getString(R.string.msg_enabling_terminal_toolbar) : getString(R.string.msg_disabling_terminal_toolbar)), true);
        terminalToolbarViewPager.setVisibility(showNow ? View.VISIBLE : View.GONE);
        if (showNow && isTerminalToolbarTextInputViewSelected()) {
            // Focus the text input view if just revealed.
            findViewById(R.id.terminal_toolbar_text_input).requestFocus();
        }
    }

    private void saveTerminalToolbarTextInput(Bundle savedInstanceState) {
        if (savedInstanceState == null) return;

        final EditText textInputView = findViewById(R.id.terminal_toolbar_text_input);
        if (textInputView != null) {
            String textInput = textInputView.getText().toString();
            if (!textInput.isEmpty()) savedInstanceState.putString(ARG_TERMINAL_TOOLBAR_TEXT_INPUT, textInput);
        }
    }



    private void setSettingsButtonView() {
        ImageButton settingsButton = findViewById(R.id.settings_button);
        settingsButton.setOnClickListener(v -> {
            ActivityUtils.startActivity(this, new Intent(this, SettingsActivity.class));
        });
    }

    private void setNewSessionButtonView() {
        View newSessionButton = findViewById(R.id.new_session_button);
        newSessionButton.setOnClickListener(v -> mTermuxTerminalSessionActivityClient.addNewSession(false, null));
        newSessionButton.setOnLongClickListener(v -> {
            TextInputDialogUtils.textInput(TermuxActivity.this, R.string.title_create_named_session, null,
                R.string.action_create_named_session_confirm, text -> mTermuxTerminalSessionActivityClient.addNewSession(false, text),
                R.string.action_new_session_failsafe, text -> mTermuxTerminalSessionActivityClient.addNewSession(true, text),
                -1, null, null);
            return true;
        });
    }

    private void setToggleKeyboardView() {
        findViewById(R.id.toggle_keyboard_button).setOnClickListener(v -> {
            mTermuxTerminalViewClient.onToggleSoftKeyboardRequest();
            getDrawer().closeDrawers();
        });

        findViewById(R.id.toggle_keyboard_button).setOnLongClickListener(v -> {
            toggleTerminalToolbar();
            return true;
        });
    }





    @SuppressLint("RtlHardcoded")
    @Override
    public void onBackPressed() {
        if (getDrawer().isDrawerOpen(Gravity.LEFT)) {
            getDrawer().closeDrawers();
        } else {
            finishActivityIfNotFinishing();
        }
    }

    public void finishActivityIfNotFinishing() {
        // prevent duplicate calls to finish() if called from multiple places
        if (!TermuxActivity.this.isFinishing()) {
            finish();
        }
    }

    /** Show a toast and dismiss the last one if still visible. */
    public void showToast(String text, boolean longDuration) {
        if (text == null || text.isEmpty()) return;
        if (mLastToast != null) mLastToast.cancel();
        mLastToast = Toast.makeText(TermuxActivity.this, text, longDuration ? Toast.LENGTH_LONG : Toast.LENGTH_SHORT);
        mLastToast.setGravity(Gravity.TOP, 0, 0);
        mLastToast.show();
    }



    @Override
    public void onCreateContextMenu(ContextMenu menu, View v, ContextMenuInfo menuInfo) {
        TerminalSession currentSession = getCurrentSession();
        if (currentSession == null) return;

        boolean autoFillEnabled = mTerminalView.isAutoFillEnabled();

        menu.add(Menu.NONE, CONTEXT_MENU_SELECT_URL_ID, Menu.NONE, R.string.action_select_url);
        menu.add(Menu.NONE, CONTEXT_MENU_SHARE_TRANSCRIPT_ID, Menu.NONE, R.string.action_share_transcript);
        if (!DataUtils.isNullOrEmpty(mTerminalView.getStoredSelectedText()))
            menu.add(Menu.NONE, CONTEXT_MENU_SHARE_SELECTED_TEXT, Menu.NONE, R.string.action_share_selected_text);
        if (autoFillEnabled)
            menu.add(Menu.NONE, CONTEXT_MENU_AUTOFILL_USERNAME, Menu.NONE, R.string.action_autofill_username);
        if (autoFillEnabled)
            menu.add(Menu.NONE, CONTEXT_MENU_AUTOFILL_PASSWORD, Menu.NONE, R.string.action_autofill_password);
        menu.add(Menu.NONE, CONTEXT_MENU_RESET_TERMINAL_ID, Menu.NONE, R.string.action_reset_terminal);
        menu.add(Menu.NONE, CONTEXT_MENU_KILL_PROCESS_ID, Menu.NONE, getResources().getString(R.string.action_kill_process, getCurrentSession().getPid())).setEnabled(currentSession.isRunning());
        menu.add(Menu.NONE, CONTEXT_MENU_STYLING_ID, Menu.NONE, R.string.action_style_terminal);
        menu.add(Menu.NONE, CONTEXT_MENU_TOGGLE_KEEP_SCREEN_ON, Menu.NONE, R.string.action_toggle_keep_screen_on).setCheckable(true).setChecked(mPreferences.shouldKeepScreenOn());
        menu.add(Menu.NONE, CONTEXT_MENU_HELP_ID, Menu.NONE, R.string.action_open_help);
        menu.add(Menu.NONE, CONTEXT_MENU_SETTINGS_ID, Menu.NONE, R.string.action_open_settings);
        menu.add(Menu.NONE, CONTEXT_MENU_REPORT_ID, Menu.NONE, R.string.action_report_issue);
    }

    /** Hook system menu to show context menu instead. */
    @Override
    public boolean onCreateOptionsMenu(Menu menu) {
        mTerminalView.showContextMenu();
        return false;
    }

    @Override
    public boolean onContextItemSelected(MenuItem item) {
        TerminalSession session = getCurrentSession();

        switch (item.getItemId()) {
            case CONTEXT_MENU_SELECT_URL_ID:
                mTermuxTerminalViewClient.showUrlSelection();
                return true;
            case CONTEXT_MENU_SHARE_TRANSCRIPT_ID:
                mTermuxTerminalViewClient.shareSessionTranscript();
                return true;
            case CONTEXT_MENU_SHARE_SELECTED_TEXT:
                mTermuxTerminalViewClient.shareSelectedText();
                return true;
            case CONTEXT_MENU_AUTOFILL_USERNAME:
                mTerminalView.requestAutoFillUsername();
                return true;
            case CONTEXT_MENU_AUTOFILL_PASSWORD:
                mTerminalView.requestAutoFillPassword();
                return true;
            case CONTEXT_MENU_RESET_TERMINAL_ID:
                onResetTerminalSession(session);
                return true;
            case CONTEXT_MENU_KILL_PROCESS_ID:
                showKillSessionDialog(session);
                return true;
            case CONTEXT_MENU_STYLING_ID:
                showStylingDialog();
                return true;
            case CONTEXT_MENU_TOGGLE_KEEP_SCREEN_ON:
                toggleKeepScreenOn();
                return true;
            case CONTEXT_MENU_HELP_ID:
                ActivityUtils.startActivity(this, new Intent(this, HelpActivity.class));
                return true;
            case CONTEXT_MENU_SETTINGS_ID:
                ActivityUtils.startActivity(this, new Intent(this, SettingsActivity.class));
                return true;
            case CONTEXT_MENU_REPORT_ID:
                mTermuxTerminalViewClient.reportIssueFromTranscript();
                return true;
            default:
                return super.onContextItemSelected(item);
        }
    }

    @Override
    public void onContextMenuClosed(Menu menu) {
        super.onContextMenuClosed(menu);
        // onContextMenuClosed() is triggered twice if back button is pressed to dismiss instead of tap for some reason
        mTerminalView.onContextMenuClosed(menu);
    }

    private void showKillSessionDialog(TerminalSession session) {
        if (session == null) return;

        final AlertDialog.Builder b = new AlertDialog.Builder(this);
        b.setIcon(android.R.drawable.ic_dialog_alert);
        b.setMessage(R.string.title_confirm_kill_process);
        b.setPositiveButton(android.R.string.yes, (dialog, id) -> {
            dialog.dismiss();
            session.finishIfRunning();
        });
        b.setNegativeButton(android.R.string.no, null);
        b.show();
    }

    private void onResetTerminalSession(TerminalSession session) {
        if (session != null) {
            session.reset();
            showToast(getResources().getString(R.string.msg_terminal_reset), true);

            if (mTermuxTerminalSessionActivityClient != null)
                mTermuxTerminalSessionActivityClient.onResetTerminalSession();
        }
    }

    private void showStylingDialog() {
        Intent stylingIntent = new Intent();
        stylingIntent.setClassName(TermuxConstants.TERMUX_STYLING_PACKAGE_NAME, TermuxConstants.TERMUX_STYLING_APP.TERMUX_STYLING_ACTIVITY_NAME);
        try {
            startActivity(stylingIntent);
        } catch (ActivityNotFoundException | IllegalArgumentException e) {
            // The startActivity() call is not documented to throw IllegalArgumentException.
            // However, crash reporting shows that it sometimes does, so catch it here.
            new AlertDialog.Builder(this).setMessage(getString(R.string.error_styling_not_installed))
                .setPositiveButton(R.string.action_styling_install,
                    (dialog, which) -> ActivityUtils.startActivity(this, new Intent(Intent.ACTION_VIEW, Uri.parse(TermuxConstants.TERMUX_STYLING_FDROID_PACKAGE_URL))))
                .setNegativeButton(android.R.string.cancel, null).show();
        }
    }
    private void toggleKeepScreenOn() {
        if (mTerminalView.getKeepScreenOn()) {
            mTerminalView.setKeepScreenOn(false);
            mPreferences.setKeepScreenOn(false);
        } else {
            mTerminalView.setKeepScreenOn(true);
            mPreferences.setKeepScreenOn(true);
        }
    }



    /**
     * For processes to access primary external storage (/sdcard, /storage/emulated/0, ~/storage/shared),
     * termux needs to be granted legacy WRITE_EXTERNAL_STORAGE or MANAGE_EXTERNAL_STORAGE permissions
     * if targeting targetSdkVersion 30 (android 11) and running on sdk 30 (android 11) and higher.
     */
    public void requestStoragePermission(boolean isPermissionCallback) {
        new Thread() {
            @Override
            public void run() {
                // Do not ask for permission again
                int requestCode = isPermissionCallback ? -1 : PermissionUtils.REQUEST_GRANT_STORAGE_PERMISSION;

                // If permission is granted, then also setup storage symlinks.
                if(PermissionUtils.checkAndRequestLegacyOrManageExternalStoragePermission(
                    TermuxActivity.this, requestCode, !isPermissionCallback)) {
                    if (isPermissionCallback)
                        Logger.logInfoAndShowToast(TermuxActivity.this, LOG_TAG,
                            getString(com.termux.shared.R.string.msg_storage_permission_granted_on_request));

                    TermuxInstaller.setupStorageSymlinks(TermuxActivity.this);
                } else {
                    if (isPermissionCallback)
                        Logger.logInfoAndShowToast(TermuxActivity.this, LOG_TAG,
                            getString(com.termux.shared.R.string.msg_storage_permission_not_granted_on_request));
                }
            }
        }.start();
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, @Nullable Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        Logger.logVerbose(LOG_TAG, "onActivityResult: requestCode: " + requestCode + ", resultCode: "  + resultCode + ", data: "  + IntentUtils.getIntentString(data));
        if (requestCode == PermissionUtils.REQUEST_GRANT_STORAGE_PERMISSION) {
            requestStoragePermission(true);
        }
    }

    @Override
    public void onRequestPermissionsResult(int requestCode, @NonNull String[] permissions, @NonNull int[] grantResults) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults);
        Logger.logVerbose(LOG_TAG, "onRequestPermissionsResult: requestCode: " + requestCode + ", permissions: "  + Arrays.toString(permissions) + ", grantResults: "  + Arrays.toString(grantResults));
        if (requestCode == PermissionUtils.REQUEST_GRANT_STORAGE_PERMISSION) {
            requestStoragePermission(true);
        }
    }



    public int getNavBarHeight() {
        return mNavBarHeight;
    }

    public TermuxActivityRootView getTermuxActivityRootView() {
        return mTermuxActivityRootView;
    }

    public View getTermuxActivityBottomSpaceView() {
        return mTermuxActivityBottomSpaceView;
    }

    public ExtraKeysView getExtraKeysView() {
        return mExtraKeysView;
    }

    public TermuxTerminalExtraKeys getTermuxTerminalExtraKeys() {
        return mTermuxTerminalExtraKeys;
    }

    public void setExtraKeysView(ExtraKeysView extraKeysView) {
        mExtraKeysView = extraKeysView;
    }

    public DrawerLayout getDrawer() {
        return (DrawerLayout) findViewById(R.id.drawer_layout);
    }


    public ViewPager getTerminalToolbarViewPager() {
        return (ViewPager) findViewById(R.id.terminal_toolbar_view_pager);
    }

    public float getTerminalToolbarDefaultHeight() {
        return mTerminalToolbarDefaultHeight;
    }

    public boolean isTerminalViewSelected() {
        return getTerminalToolbarViewPager().getCurrentItem() == 0;
    }

    public boolean isTerminalToolbarTextInputViewSelected() {
        return getTerminalToolbarViewPager().getCurrentItem() == 1;
    }


    public void termuxSessionListNotifyUpdated() {
        mTermuxSessionListViewController.notifyDataSetChanged();
        m7lRefreshTabs();
    }

    public boolean isVisible() {
        return mIsVisible;
    }

    public boolean isOnResumeAfterOnCreate() {
        return mIsOnResumeAfterOnCreate;
    }

    public boolean isActivityRecreated() {
        return mIsActivityRecreated;
    }



    public TermuxService getTermuxService() {
        return mTermuxService;
    }

    public TerminalView getTerminalView() {
        return mTerminalView;
    }

    public TermuxTerminalViewClient getTermuxTerminalViewClient() {
        return mTermuxTerminalViewClient;
    }

    public TermuxTerminalSessionActivityClient getTermuxTerminalSessionClient() {
        return mTermuxTerminalSessionActivityClient;
    }

    @Nullable
    public TerminalSession getCurrentSession() {
        if (mTerminalView != null)
            return mTerminalView.getCurrentSession();
        else
            return null;
    }

    public TermuxAppSharedPreferences getPreferences() {
        return mPreferences;
    }

    public TermuxAppSharedProperties getProperties() {
        return mProperties;
    }




    public static void updateTermuxActivityStyling(Context context, boolean recreateActivity) {
        // Make sure that terminal styling is always applied.
        Intent stylingIntent = new Intent(TERMUX_ACTIVITY.ACTION_RELOAD_STYLE);
        stylingIntent.putExtra(TERMUX_ACTIVITY.EXTRA_RECREATE_ACTIVITY, recreateActivity);
        context.sendBroadcast(stylingIntent);
    }

    private void registerTermuxActivityBroadcastReceiver() {
        IntentFilter intentFilter = new IntentFilter();
        intentFilter.addAction(TERMUX_ACTIVITY.ACTION_NOTIFY_APP_CRASH);
        intentFilter.addAction(TERMUX_ACTIVITY.ACTION_RELOAD_STYLE);
        intentFilter.addAction(TERMUX_ACTIVITY.ACTION_REQUEST_PERMISSIONS);

        registerReceiver(mTermuxActivityBroadcastReceiver, intentFilter);
    }

    private void unregisterTermuxActivityBroadcastReceiver() {
        unregisterReceiver(mTermuxActivityBroadcastReceiver);
    }

    private void fixTermuxActivityBroadcastReceiverIntent(Intent intent) {
        if (intent == null) return;

        String extraReloadStyle = intent.getStringExtra(TERMUX_ACTIVITY.EXTRA_RELOAD_STYLE);
        if ("storage".equals(extraReloadStyle)) {
            intent.removeExtra(TERMUX_ACTIVITY.EXTRA_RELOAD_STYLE);
            intent.setAction(TERMUX_ACTIVITY.ACTION_REQUEST_PERMISSIONS);
        }
    }

    class TermuxActivityBroadcastReceiver extends BroadcastReceiver {
        @Override
        public void onReceive(Context context, Intent intent) {
            if (intent == null) return;

            if (mIsVisible) {
                fixTermuxActivityBroadcastReceiverIntent(intent);

                switch (intent.getAction()) {
                    case TERMUX_ACTIVITY.ACTION_NOTIFY_APP_CRASH:
                        Logger.logDebug(LOG_TAG, "Received intent to notify app crash");
                        TermuxCrashUtils.notifyAppCrashFromCrashLogFile(context, LOG_TAG);
                        return;
                    case TERMUX_ACTIVITY.ACTION_RELOAD_STYLE:
                        Logger.logDebug(LOG_TAG, "Received intent to reload styling");
                        reloadActivityStyling(intent.getBooleanExtra(TERMUX_ACTIVITY.EXTRA_RECREATE_ACTIVITY, true));
                        return;
                    case TERMUX_ACTIVITY.ACTION_REQUEST_PERMISSIONS:
                        Logger.logDebug(LOG_TAG, "Received intent to request storage permissions");
                        requestStoragePermission(false);
                        return;
                    default:
                }
            }
        }
    }

    private void reloadActivityStyling(boolean recreateActivity) {
        if (mProperties != null) {
            reloadProperties();

            if (mExtraKeysView != null) {
                mExtraKeysView.setButtonTextAllCaps(mProperties.shouldExtraKeysTextBeAllCaps());
                mExtraKeysView.reload(mTermuxTerminalExtraKeys.getExtraKeysInfo(), mTerminalToolbarDefaultHeight);
            }

            // Update NightMode.APP_NIGHT_MODE
            TermuxThemeUtils.setAppNightMode(mProperties.getNightMode());
        }

        setMargins();
        setTerminalToolbarHeight();

        FileReceiverActivity.updateFileReceiverActivityComponentsState(this);

        if (mTermuxTerminalSessionActivityClient != null)
            mTermuxTerminalSessionActivityClient.onReloadActivityStyling();

        if (mTermuxTerminalViewClient != null)
            mTermuxTerminalViewClient.onReloadActivityStyling();

        // To change the activity and drawer theme, activity needs to be recreated.
        // It will destroy the activity, including all stored variables and views, and onCreate()
        // will be called again. Extra keys input text, terminal sessions and transcripts will be preserved.
        if (recreateActivity) {
            Logger.logDebug(LOG_TAG, "Recreating activity");
            TermuxActivity.this.recreate();
        }
    }



    public static void startTermuxActivity(@NonNull final Context context) {
        ActivityUtils.startActivity(context, newInstance(context));
    }

    public static Intent newInstance(@NonNull final Context context) {
        Intent intent = new Intent(context, TermuxActivity.class);
        intent.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        return intent;
    }


    /** M7L: animated gradient banner that always stays above the terminal. */
    private void setupM7LBanner() {
        final android.widget.TextView tv = findViewById(R.id.m7l_banner);
        if (tv == null) return;
        tv.setOnClickListener(v -> startActivity(new Intent(this, M7LHomeActivity.class)));
        if (getSharedPreferences("m7l_prefs", MODE_PRIVATE).getBoolean("root_mode", false)) tv.setText("M7L TEAM TERMUX  #ROOT");
        tv.post(() -> {
            float w = Math.max(tv.getWidth(), 1);
            final android.graphics.LinearGradient g = new android.graphics.LinearGradient(0, 0, w, 0,
                new int[]{0xFFE53945, 0xFF8B5CF6, 0xFF22E3D2, 0xFFE53945}, null,
                android.graphics.Shader.TileMode.MIRROR);
            tv.getPaint().setShader(g);
            final android.graphics.Matrix m = new android.graphics.Matrix();
            android.animation.ValueAnimator a = android.animation.ValueAnimator.ofFloat(0, w * 2);
            a.setDuration(3500);
            a.setRepeatCount(android.animation.ValueAnimator.INFINITE);
            a.setInterpolator(new android.view.animation.LinearInterpolator());
            a.addUpdateListener(an -> {
                m.setTranslate((float) an.getAnimatedValue(), 0);
                g.setLocalMatrix(m);
                tv.invalidate();
            });
            a.start();
        });
    }

    // ------------------------------------------------------------------ M7L tabs (unlimited pages)

    /** Sessions the user closed from the tab bar: remove them as soon as their process exits. */
    public final java.util.Set<TerminalSession> m7lClosing = java.util.Collections.newSetFromMap(new java.util.WeakHashMap<>());
    private android.widget.LinearLayout m7lTabs;
    private android.widget.HorizontalScrollView m7lTabsScroll;
    private android.widget.TextView m7lRootBtn;

    private int m7lDp(float v) { return (int) (v * getResources().getDisplayMetrics().density + 0.5f); }

    // ------------------------------------------------------------------ M7L install progress card (same look as the app)
    // The shell installer (~/.m7l/m7l_install.sh) writes ~/.m7l/progress:  state \t percent \t title \t message \t logfile
    private android.widget.FrameLayout m7lProgWrap;
    private android.widget.LinearLayout m7lProgCard;
    private android.widget.TextView m7lProgTitle, m7lProgPct, m7lProgStatus, m7lProgLog;
    private android.graphics.drawable.ClipDrawable m7lProgClip;
    private final android.os.Handler m7lProgHandler = new android.os.Handler(android.os.Looper.getMainLooper());
    private long m7lProgSeen = 0, m7lProgDismissed = 0;
    private float m7lProgShown = 0;
    private boolean m7lProgLoop = false;

    private void m7lProgStart() {
        if (m7lProgLoop) return;
        m7lProgLoop = true;
        m7lProgHandler.post(m7lProgTick);
    }

    private final Runnable m7lProgTick = new Runnable() {
        @Override public void run() {
            try { m7lProgUpdate(); } catch (Throwable ignored) {}
            if (!isFinishing()) m7lProgHandler.postDelayed(this, 120);
            else m7lProgLoop = false;
        }
    };

    private void m7lProgBuild() {
        if (m7lProgWrap != null) return;
        float d = getResources().getDisplayMetrics().density;
        m7lProgWrap = new android.widget.FrameLayout(this);
        m7lProgCard = new android.widget.LinearLayout(this);
        m7lProgCard.setOrientation(android.widget.LinearLayout.VERTICAL);
        int p = (int) (18 * d);
        m7lProgCard.setPadding(p, p, p, p);
        m7lProgCard.setBackground(m7lCardBg(0xFFE53945));
        m7lProgCard.setElevation(12 * d);

        android.widget.LinearLayout top = new android.widget.LinearLayout(this);
        top.setOrientation(android.widget.LinearLayout.HORIZONTAL);
        top.setGravity(android.view.Gravity.CENTER_VERTICAL);
        m7lProgTitle = new android.widget.TextView(this);
        m7lProgTitle.setTextColor(0xFFF2F4F8);
        m7lProgTitle.setTextSize(17);
        m7lProgTitle.setTypeface(android.graphics.Typeface.DEFAULT_BOLD);
        m7lProgTitle.setSingleLine(true);
        m7lProgTitle.setEllipsize(android.text.TextUtils.TruncateAt.END);
        top.addView(m7lProgTitle, new android.widget.LinearLayout.LayoutParams(0, -2, 1f));
        m7lProgPct = new android.widget.TextView(this);
        m7lProgPct.setTextSize(34);
        m7lProgPct.setTypeface(android.graphics.Typeface.DEFAULT_BOLD);
        m7lProgPct.setTextColor(0xFF22E3D2);
        m7lProgPct.setShadowLayer(14, 0, 0, 0xFF22E3D2);
        top.addView(m7lProgPct);
        m7lProgCard.addView(top);

        // gradient bar red -> purple -> cyan, clipped to the percentage (like the app)
        android.widget.FrameLayout bar = new android.widget.FrameLayout(this);
        android.graphics.drawable.GradientDrawable track = new android.graphics.drawable.GradientDrawable();
        track.setColor(0xFF232A36); track.setCornerRadius(20 * d);
        bar.setBackground(track);
        android.graphics.drawable.GradientDrawable grad = new android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.LEFT_RIGHT, new int[]{0xFFE53945, 0xFF8B5CF6, 0xFF22E3D2});
        grad.setCornerRadius(20 * d);
        m7lProgClip = new android.graphics.drawable.ClipDrawable(grad, android.view.Gravity.START, android.graphics.drawable.ClipDrawable.HORIZONTAL);
        android.view.View fill = new android.view.View(this);
        fill.setBackground(m7lProgClip);
        bar.addView(fill, new android.widget.FrameLayout.LayoutParams(-1, -1));
        android.widget.LinearLayout.LayoutParams blp = new android.widget.LinearLayout.LayoutParams(-1, (int) (12 * d));
        blp.topMargin = (int) (14 * d);
        m7lProgCard.addView(bar, blp);

        m7lProgStatus = new android.widget.TextView(this);
        m7lProgStatus.setTextSize(14);
        m7lProgStatus.setTextColor(0xFF8B96AA);
        m7lProgStatus.setSingleLine(true);
        m7lProgStatus.setEllipsize(android.text.TextUtils.TruncateAt.END);
        android.widget.LinearLayout.LayoutParams slp = new android.widget.LinearLayout.LayoutParams(-1, -2);
        slp.topMargin = (int) (12 * d);
        m7lProgCard.addView(m7lProgStatus, slp);

        m7lProgLog = new android.widget.TextView(this);
        m7lProgLog.setTypeface(android.graphics.Typeface.MONOSPACE);
        m7lProgLog.setTextSize(11.5f);
        m7lProgLog.setTextColor(0xFF4ADE80);
        m7lProgLog.setLines(8);
        int lp = (int) (12 * d);
        m7lProgLog.setPadding(lp, lp, lp, lp);
        android.graphics.drawable.GradientDrawable lbg = new android.graphics.drawable.GradientDrawable();
        lbg.setColor(0xFF0B0E13); lbg.setCornerRadius(16 * d); lbg.setStroke((int) (1.5f * d), 0xFF232A36);
        m7lProgLog.setBackground(lbg);
        android.widget.LinearLayout.LayoutParams llp = new android.widget.LinearLayout.LayoutParams(-1, -2);
        llp.topMargin = (int) (10 * d);
        m7lProgCard.addView(m7lProgLog, llp);

        // tap the card to hide it (it comes back with the next install)
        m7lProgCard.setOnClickListener(v -> { m7lProgDismissed = m7lProgSeen; m7lProgWrap.setVisibility(android.view.View.GONE); });

        android.widget.FrameLayout.LayoutParams clp = new android.widget.FrameLayout.LayoutParams(-1, -2, android.view.Gravity.CENTER);
        int m = (int) (14 * d);
        clp.leftMargin = m; clp.rightMargin = m;
        m7lProgWrap.addView(m7lProgCard, clp);
        m7lProgWrap.setVisibility(android.view.View.GONE);
        addContentView(m7lProgWrap, new android.view.ViewGroup.LayoutParams(-1, -1));
        m7lProgWrap.setClickable(false);
    }

    private android.graphics.drawable.GradientDrawable m7lCardBg(int stroke) {
        float d = getResources().getDisplayMetrics().density;
        android.graphics.drawable.GradientDrawable g = new android.graphics.drawable.GradientDrawable();
        g.setColor(0xFF141922); g.setCornerRadius(22 * d); g.setStroke((int) (2 * d), stroke);
        return g;
    }

    private void m7lProgUpdate() {
        java.io.File f = new java.io.File(com.termux.shared.termux.TermuxConstants.TERMUX_HOME_DIR_PATH + "/.m7l/progress");
        if (!f.exists()) { if (m7lProgWrap != null) m7lProgWrap.setVisibility(android.view.View.GONE); return; }
        long mt = f.lastModified();
        long age = System.currentTimeMillis() - mt;
        String[] v;
        try (java.io.BufferedReader r = new java.io.BufferedReader(new java.io.FileReader(f))) {
            String line = r.readLine(); if (line == null) return; v = line.split("\t", -1);
        } catch (Exception e) { return; }
        if (v.length < 4) return;
        String state = v[0];
        boolean running = "run".equals(state);
        // stale task (app was closed) or finished long ago -> hide
        if ((running && age > 120000) || (!running && age > 6000) || m7lProgDismissed == mt) {
            if (m7lProgWrap != null) m7lProgWrap.setVisibility(android.view.View.GONE);
            return;
        }
        m7lProgBuild();
        m7lProgSeen = mt;
        int pct = 0;
        try { pct = Integer.parseInt(v[1].trim()); } catch (Exception ignored) {}
        if (pct > 100) pct = 100;
        m7lProgShown += (pct - m7lProgShown) * 0.25f;
        if (!running) m7lProgShown = "ok".equals(state) ? 100 : pct;
        int col = "ok".equals(state) ? 0xFF22C55E : "fail".equals(state) ? 0xFFE53945 : 0xFF22E3D2;
        m7lProgCard.setBackground(m7lCardBg("ok".equals(state) ? 0xFF22C55E : 0xFFE53945));
        m7lProgTitle.setText(v[2]);
        m7lProgPct.setText(((int) m7lProgShown) + "%");
        m7lProgPct.setTextColor(col);
        m7lProgPct.setShadowLayer(14, 0, 0, col);
        m7lProgClip.setLevel((int) (m7lProgShown * 100));
        if ("ok".equals(state)) { m7lProgStatus.setText("✔  " + m7lT("Completed successfully", "تمت العملية بنجاح")); m7lProgStatus.setTextColor(0xFF22C55E); }
        else if ("fail".equals(state)) { m7lProgStatus.setText("✖  " + m7lT("Failed — check the log below", "فشلت العملية — راجع السجل بالأسفل")); m7lProgStatus.setTextColor(0xFFE53945); }
        else { m7lProgStatus.setText("⬇  " + v[3]); m7lProgStatus.setTextColor(0xFF8B96AA); }
        if (v.length > 4 && !v[4].isEmpty()) m7lProgLog.setText(m7lTail(v[4], 8));
        m7lProgWrap.setVisibility(android.view.View.VISIBLE);
    }

    private static String m7lTail(String path, int lines) {
        try (java.io.RandomAccessFile raf = new java.io.RandomAccessFile(path, "r")) {
            long len = raf.length(); long start = Math.max(0, len - 4096);
            raf.seek(start);
            byte[] b = new byte[(int) (len - start)]; raf.readFully(b);
            String[] all = new String(b, "UTF-8").replaceAll("\u001B\\[[0-9;]*[A-Za-z]", "").replace("\r", "\n").split("\n");
            StringBuilder sb = new StringBuilder(); int n = 0;
            for (int i = all.length - 1; i >= 0 && n < lines; i--) {
                if (all[i].trim().isEmpty()) continue;
                sb.insert(0, all[i] + (n == 0 ? "" : "\n")); n++;
            }
            return sb.toString();
        } catch (Exception e) { return ""; }
    }

    private android.graphics.drawable.GradientDrawable m7lRound(int color, int stroke) {
        android.graphics.drawable.GradientDrawable d = new android.graphics.drawable.GradientDrawable();
        d.setColor(color);
        d.setCornerRadius(m7lDp(12));
        d.setStroke(m7lDp(1.2f), stroke);
        return d;
    }

    private void setupM7LTabs() {
        android.widget.LinearLayout root = findViewById(R.id.activity_termux_root_view);
        if (root == null) return;
        android.widget.LinearLayout bar = new android.widget.LinearLayout(this);
        bar.setOrientation(android.widget.LinearLayout.HORIZONTAL);
        bar.setGravity(android.view.Gravity.CENTER_VERTICAL);
        bar.setBackgroundColor(0xFF121720);
        bar.setPadding(m7lDp(6), m7lDp(2), m7lDp(6), m7lDp(6));

        m7lTabsScroll = new android.widget.HorizontalScrollView(this);
        m7lTabsScroll.setHorizontalScrollBarEnabled(false);
        m7lTabs = new android.widget.LinearLayout(this);
        m7lTabs.setOrientation(android.widget.LinearLayout.HORIZONTAL);
        m7lTabsScroll.addView(m7lTabs);
        // buttons row on top (centered), page tabs on their own row underneath
        bar.setGravity(android.view.Gravity.CENTER);

        android.widget.TextView add = new android.widget.TextView(this);
        add.setText("+");
        add.setTextSize(20);
        add.setTextColor(0xFF22E3D2);
        add.setTypeface(android.graphics.Typeface.DEFAULT_BOLD);
        add.setGravity(android.view.Gravity.CENTER);
        add.setBackground(m7lRound(0xFF1F2632, 0xFF22E3D2));
        add.setOnClickListener(v -> {
            if (m7lRootMode()) m7lNewRootSession();
            else if (mTermuxTerminalSessionActivityClient != null)
                mTermuxTerminalSessionActivityClient.addNewSession(false, null);
            m7lRefreshTabs();
        });
        android.widget.TextView back = new android.widget.TextView(this);
        back.setText("⬅");
        back.setTextSize(18);
        back.setTextColor(0xFF22C55E);
        back.setTypeface(android.graphics.Typeface.DEFAULT_BOLD);
        back.setGravity(android.view.Gravity.CENTER);
        back.setBackground(m7lRound(0xFF1F2632, 0xFF22C55E));
        back.setOnClickListener(v -> m7lBack());
        bar.addView(back, new android.widget.LinearLayout.LayoutParams(m7lDp(56), m7lDp(36)));

        android.widget.TextView restart = new android.widget.TextView(this);
        restart.setText("⟳");
        restart.setTextSize(20);
        restart.setTextColor(0xFF8B5CF6);
        restart.setTypeface(android.graphics.Typeface.DEFAULT_BOLD);
        restart.setGravity(android.view.Gravity.CENTER);
        restart.setBackground(m7lRound(0xFF1F2632, 0xFF8B5CF6));
        restart.setOnClickListener(v -> m7lRestartCurrent());
        android.widget.LinearLayout.LayoutParams rlp = new android.widget.LinearLayout.LayoutParams(m7lDp(56), m7lDp(36));
        rlp.leftMargin = m7lDp(8);
        bar.addView(restart, rlp);

        m7lRootBtn = new android.widget.TextView(this);
        m7lRootBtn.setText("#");
        m7lRootBtn.setTextSize(18);
        m7lRootBtn.setTypeface(android.graphics.Typeface.DEFAULT_BOLD);
        m7lRootBtn.setGravity(android.view.Gravity.CENTER);
        m7lRootBtn.setOnClickListener(v -> m7lToggleRoot());
        android.widget.LinearLayout.LayoutParams rtp = new android.widget.LinearLayout.LayoutParams(m7lDp(56), m7lDp(36));
        rtp.leftMargin = m7lDp(8);
        bar.addView(m7lRootBtn, rtp);
        m7lUpdateRootUi();

        android.widget.TextView folder = new android.widget.TextView(this);
        folder.setText("📁");
        folder.setTextSize(16);
        folder.setGravity(android.view.Gravity.CENTER);
        folder.setBackground(m7lRound(0xFF1F2632, 0xFFF59E0B));
        folder.setOnClickListener(v -> m7lPickFolder());
        android.widget.LinearLayout.LayoutParams flp = new android.widget.LinearLayout.LayoutParams(m7lDp(56), m7lDp(36));
        flp.leftMargin = m7lDp(8);
        bar.addView(folder, flp);

        android.widget.LinearLayout.LayoutParams alp = new android.widget.LinearLayout.LayoutParams(m7lDp(56), m7lDp(36));
        alp.leftMargin = m7lDp(8);
        bar.addView(add, alp);

        int idx = 0;
        View banner = findViewById(R.id.m7l_banner);
        if (banner != null) idx = root.indexOfChild(banner) + 1;
        root.addView(bar, idx, new android.widget.LinearLayout.LayoutParams(-1, -2));
        android.widget.LinearLayout tabsRow = new android.widget.LinearLayout(this);
        tabsRow.setBackgroundColor(0xFF121720);
        tabsRow.setPadding(m7lDp(6), 0, m7lDp(6), m7lDp(6));
        tabsRow.addView(m7lTabsScroll, new android.widget.LinearLayout.LayoutParams(-1, -2));
        root.addView(tabsRow, idx + 1, new android.widget.LinearLayout.LayoutParams(-1, -2));
    }

    /** Rebuild the tab bar from the current list of sessions. */
    public void m7lRefreshTabs() {
        if (m7lTabs == null) return;
        runOnUiThread(() -> {
            m7lTabs.removeAllViews();
            TermuxService service = mTermuxService;
            if (service == null) return;
            TerminalSession current = getCurrentSession();
            java.util.List<com.termux.shared.termux.shell.command.runner.terminal.TermuxSession> list = service.getTermuxSessions();
            View currentChip = null;
            for (int i = 0; i < list.size(); i++) {
                final TerminalSession ts = list.get(i).getTerminalSession();
                final int index = i;
                boolean isCurrent = ts == current;

                android.widget.LinearLayout chip = new android.widget.LinearLayout(this);
                chip.setOrientation(android.widget.LinearLayout.HORIZONTAL);
                chip.setGravity(android.view.Gravity.CENTER_VERTICAL);
                chip.setPadding(m7lDp(12), m7lDp(6), m7lDp(6), m7lDp(6));
                chip.setBackground(m7lRound(isCurrent ? 0xFF2A1A22 : 0xFF181D26, isCurrent ? 0xFFE53945 : 0xFF2A3140));

                String name = ts.mSessionName;
                if (name == null || name.isEmpty()) name = ts.getTitle();
                if (name == null || name.isEmpty()) name = "Terminal";
                if (name.length() > 16) name = name.substring(0, 15) + "…";

                android.widget.TextView label = new android.widget.TextView(this);
                label.setText((i + 1) + "  " + name);
                label.setTextSize(13);
                label.setSingleLine(true);
                label.setTextColor(isCurrent ? 0xFFFFFFFF : 0xFF8A93A6);
                if (isCurrent) label.setTypeface(android.graphics.Typeface.DEFAULT_BOLD);
                chip.addView(label);

                android.widget.TextView close = new android.widget.TextView(this);
                close.setText("✕");
                close.setTextSize(13);
                close.setTextColor(isCurrent ? 0xFFE53945 : 0xFF8A93A6);
                close.setPadding(m7lDp(10), 0, m7lDp(6), 0);
                close.setOnClickListener(v -> m7lConfirmClose(ts));
                chip.addView(close);

                chip.setOnClickListener(v -> {
                    if (mTermuxTerminalSessionActivityClient != null)
                        mTermuxTerminalSessionActivityClient.switchToSession(index);
                    m7lRefreshTabs();
                });

                android.widget.LinearLayout.LayoutParams lp = new android.widget.LinearLayout.LayoutParams(-2, m7lDp(34));
                lp.rightMargin = m7lDp(6);
                m7lTabs.addView(chip, lp);
                if (isCurrent) currentChip = chip;
            }
            final View cc = currentChip;
            if (cc != null) m7lTabsScroll.post(() -> m7lTabsScroll.smoothScrollTo(Math.max(0, cc.getLeft() - m7lDp(40)), 0));
        });
    }

    private void m7lCloseSession(TerminalSession ts) {
        if (mTermuxTerminalSessionActivityClient == null || ts == null) return;
        if (ts.isRunning()) {
            m7lClosing.add(ts);
            ts.finishIfRunning(); // removed in onSessionFinished once the process is gone
        } else {
            mTermuxTerminalSessionActivityClient.removeFinishedSession(ts);
        }
        m7lRefreshTabs();
    }


    // ------------------------------------------------------------------ M7L dialogs

    private boolean m7lAr() {
        return "ar".equals(getSharedPreferences("m7l_prefs", MODE_PRIVATE).getString("lang", "en"));
    }

    private String m7lT(String en, String ar) { return m7lAr() ? ar : en; }

    /** Builds a dark rounded dialog shell; returns {dialog, contentContainer}. */
    private Object[] m7lDialogShell(String icon, int accent, String title) {
        final android.app.Dialog d = new android.app.Dialog(this);
        d.requestWindowFeature(android.view.Window.FEATURE_NO_TITLE);
        android.widget.LinearLayout box = new android.widget.LinearLayout(this);
        box.setOrientation(android.widget.LinearLayout.VERTICAL);
        box.setPadding(m7lDp(22), m7lDp(22), m7lDp(22), m7lDp(18));
        android.graphics.drawable.GradientDrawable bg = new android.graphics.drawable.GradientDrawable();
        bg.setColor(0xFF161B24);
        bg.setCornerRadius(m7lDp(24));
        bg.setStroke(m7lDp(1.5f), accent);
        box.setBackground(bg);

        android.widget.TextView ic = new android.widget.TextView(this);
        ic.setText(icon);
        ic.setTextSize(26);
        ic.setGravity(android.view.Gravity.CENTER);
        android.graphics.drawable.GradientDrawable icBg = new android.graphics.drawable.GradientDrawable();
        icBg.setShape(android.graphics.drawable.GradientDrawable.OVAL);
        icBg.setColor((accent & 0x00FFFFFF) | 0x33000000);
        icBg.setStroke(m7lDp(1.5f), accent);
        ic.setBackground(icBg);
        android.widget.LinearLayout.LayoutParams icl = new android.widget.LinearLayout.LayoutParams(m7lDp(60), m7lDp(60));
        icl.gravity = android.view.Gravity.CENTER_HORIZONTAL;
        box.addView(ic, icl);

        android.widget.TextView tt = new android.widget.TextView(this);
        tt.setText(title);
        tt.setTextSize(19);
        tt.setTextColor(0xFFF2F4F8);
        tt.setTypeface(android.graphics.Typeface.DEFAULT_BOLD);
        tt.setGravity(android.view.Gravity.CENTER);
        tt.setPadding(0, m7lDp(14), 0, m7lDp(6));
        box.addView(tt);

        android.widget.LinearLayout content = new android.widget.LinearLayout(this);
        content.setOrientation(android.widget.LinearLayout.VERTICAL);
        box.addView(content, new android.widget.LinearLayout.LayoutParams(-1, -2));

        d.setContentView(box);
        android.view.Window w = d.getWindow();
        if (w != null) {
            w.setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(android.graphics.Color.TRANSPARENT));
            w.setLayout((int) (getResources().getDisplayMetrics().widthPixels * 0.88f), -2);
            w.setDimAmount(0.7f);
        }
        box.setScaleX(0.85f); box.setScaleY(0.85f); box.setAlpha(0f);
        d.setOnShowListener(x -> box.animate().scaleX(1f).scaleY(1f).alpha(1f).setDuration(260)
            .setInterpolator(new android.view.animation.OvershootInterpolator(1.6f)).start());
        return new Object[]{d, content};
    }

    private android.widget.TextView m7lButton(String text, int c1, int c2, boolean filled) {
        android.widget.TextView b = new android.widget.TextView(this);
        b.setText(text);
        b.setTextSize(15);
        b.setTypeface(android.graphics.Typeface.DEFAULT_BOLD);
        b.setGravity(android.view.Gravity.CENTER);
        b.setPadding(m7lDp(12), m7lDp(13), m7lDp(12), m7lDp(13));
        if (filled) {
            android.graphics.drawable.GradientDrawable g = new android.graphics.drawable.GradientDrawable(
                android.graphics.drawable.GradientDrawable.Orientation.LEFT_RIGHT, new int[]{c1, c2});
            g.setCornerRadius(m7lDp(16));
            b.setBackground(g);
            b.setTextColor(0xFFFFFFFF);
        } else {
            b.setBackground(m7lRound(0xFF1F2632, 0xFF2A3140));
            b.setTextColor(0xFFC9CED8);
        }
        return b;
    }

    private void m7lConfirmClose(TerminalSession ts) {
        if (ts == null) return;
        String name = ts.mSessionName;
        if (name == null || name.isEmpty()) name = "Terminal";
        Object[] shell = m7lDialogShell("🗑", 0xFFE53945, m7lT("Close this page?", "إغلاق هذه الصفحة؟"));
        final android.app.Dialog d = (android.app.Dialog) shell[0];
        android.widget.LinearLayout content = (android.widget.LinearLayout) shell[1];

        android.widget.TextView msg = new android.widget.TextView(this);
        String body = "“" + name + "”";
        if (ts.isRunning()) body += "\n" + m7lT("Anything running in it will be stopped.", "أي شيء يعمل فيها سيتم إيقافه.");
        msg.setText(body);
        msg.setTextSize(14);
        msg.setTextColor(0xFF8A93A6);
        msg.setGravity(android.view.Gravity.CENTER);
        msg.setPadding(0, 0, 0, m7lDp(18));
        content.addView(msg);

        android.widget.LinearLayout row = new android.widget.LinearLayout(this);
        row.setOrientation(android.widget.LinearLayout.HORIZONTAL);
        android.widget.TextView cancel = m7lButton(m7lT("Cancel", "إلغاء"), 0, 0, false);
        android.widget.TextView ok = m7lButton(m7lT("Close", "إغلاق"), 0xFFE53945, 0xFF8B5CF6, true);
        cancel.setOnClickListener(v -> d.dismiss());
        ok.setOnClickListener(v -> { d.dismiss(); m7lCloseSession(ts); });
        row.addView(cancel, new android.widget.LinearLayout.LayoutParams(0, -2, 1f));
        android.widget.LinearLayout.LayoutParams okp = new android.widget.LinearLayout.LayoutParams(0, -2, 1f);
        okp.leftMargin = m7lDp(10);
        row.addView(ok, okp);
        content.addView(row);
        d.show();
    }

    // ------------------------------------------------------------------ M7L folder picker

    private void m7lPickFolder() {
        java.io.File start = new java.io.File(android.os.Environment.getExternalStorageDirectory().getAbsolutePath());
        if (start.listFiles() == null) start = new java.io.File(TermuxConstants.TERMUX_HOME_DIR_PATH);
        m7lShowFolderDialog(start);
    }

    private void m7lShowFolderDialog(final java.io.File dir) {
        Object[] shell = m7lDialogShell("📁", 0xFFF59E0B, m7lT("Open folder in a new page", "فتح مجلد في صفحة جديدة"));
        final android.app.Dialog d = (android.app.Dialog) shell[0];
        android.widget.LinearLayout content = (android.widget.LinearLayout) shell[1];

        // current path
        android.widget.TextView path = new android.widget.TextView(this);
        path.setText(dir.getAbsolutePath());
        path.setTextSize(12);
        path.setTypeface(android.graphics.Typeface.MONOSPACE);
        path.setTextColor(0xFF22E3D2);
        path.setPadding(m7lDp(12), m7lDp(10), m7lDp(12), m7lDp(10));
        path.setBackground(m7lRound(0xFF0A0D12, 0xFF2A3140));
        content.addView(path);

        // shortcuts
        android.widget.LinearLayout quick = new android.widget.LinearLayout(this);
        quick.setOrientation(android.widget.LinearLayout.HORIZONTAL);
        quick.setPadding(0, m7lDp(10), 0, m7lDp(6));
        String sd = android.os.Environment.getExternalStorageDirectory().getAbsolutePath();
        String[][] shortcuts = {
            {"📱 " + m7lT("Storage", "الذاكرة"), sd},
            {"⬇ " + m7lT("Download", "التنزيلات"), sd + "/Download"},
            {"🏠 Home", TermuxConstants.TERMUX_HOME_DIR_PATH},
        };
        for (String[] sc : shortcuts) {
            android.widget.TextView chip = new android.widget.TextView(this);
            chip.setText(sc[0]);
            chip.setTextSize(12);
            chip.setTextColor(0xFFC9CED8);
            chip.setGravity(android.view.Gravity.CENTER);
            chip.setSingleLine(true);
            chip.setPadding(m7lDp(6), m7lDp(8), m7lDp(6), m7lDp(8));
            chip.setBackground(m7lRound(0xFF1F2632, 0xFF2A3140));
            final java.io.File target = new java.io.File(sc[1]);
            chip.setOnClickListener(v -> { d.dismiss(); m7lShowFolderDialog(target); });
            android.widget.LinearLayout.LayoutParams cl = new android.widget.LinearLayout.LayoutParams(0, -2, 1f);
            cl.rightMargin = m7lDp(6);
            quick.addView(chip, cl);
        }
        content.addView(quick);

        // folder list
        android.widget.ScrollView sv = new android.widget.ScrollView(this);
        android.widget.LinearLayout list = new android.widget.LinearLayout(this);
        list.setOrientation(android.widget.LinearLayout.VERTICAL);
        sv.addView(list);

        java.io.File parent = dir.getParentFile();
        if (parent != null && parent.canRead()) list.addView(m7lFolderRow("⬆  ..", () -> { d.dismiss(); m7lShowFolderDialog(parent); }));

        java.io.File[] kids = dir.listFiles();
        if (kids == null) {
            android.widget.TextView no = new android.widget.TextView(this);
            no.setText(m7lT("Can't read this folder. Allow storage access first.", "لا يمكن قراءة هذا المجلد. امنح صلاحية الملفات أولاً."));
            no.setTextColor(0xFFE53945);
            no.setTextSize(13);
            no.setPadding(m7lDp(8), m7lDp(12), m7lDp(8), m7lDp(8));
            list.addView(no);
            list.addView(m7lFolderRow("🔓  " + m7lT("Grant storage access", "منح صلاحية الملفات"), () -> {
                d.dismiss();
                requestStoragePermission(false);
            }));
        } else {
            java.util.Arrays.sort(kids, (a, b) -> a.getName().compareToIgnoreCase(b.getName()));
            int shown = 0;
            for (java.io.File k : kids) {
                if (!k.isDirectory() || k.getName().startsWith(".")) continue;
                final java.io.File kk = k;
                list.addView(m7lFolderRow("📁  " + k.getName(), () -> { d.dismiss(); m7lShowFolderDialog(kk); }));
                shown++;
            }
            if (shown == 0) {
                android.widget.TextView no = new android.widget.TextView(this);
                no.setText(m7lT("No sub-folders", "لا توجد مجلدات فرعية"));
                no.setTextColor(0xFF8A93A6);
                no.setGravity(android.view.Gravity.CENTER);
                no.setPadding(0, m7lDp(14), 0, m7lDp(14));
                list.addView(no);
            }
        }
        content.addView(sv, new android.widget.LinearLayout.LayoutParams(-1, m7lDp(260)));

        android.widget.LinearLayout row = new android.widget.LinearLayout(this);
        row.setOrientation(android.widget.LinearLayout.HORIZONTAL);
        row.setPadding(0, m7lDp(14), 0, 0);
        android.widget.TextView newPage = m7lButton(m7lT("New page", "صفحة جديدة"), 0, 0, false);
        android.widget.TextView use = m7lButton(m7lT("Use here", "استخدم هنا"), 0xFFF59E0B, 0xFFE53945, true);
        newPage.setOnClickListener(v -> { d.dismiss(); m7lOpenInFolder(dir); });
        use.setOnClickListener(v -> { d.dismiss(); m7lUseFolderInCurrent(dir); });
        row.addView(newPage, new android.widget.LinearLayout.LayoutParams(0, -2, 1f));
        android.widget.LinearLayout.LayoutParams op = new android.widget.LinearLayout.LayoutParams(0, -2, 1.4f);
        op.leftMargin = m7lDp(10);
        row.addView(use, op);
        content.addView(row);

        android.widget.TextView hint = new android.widget.TextView(this);
        hint.setText(m7lT("Use here: a running tool restarts inside this folder; a normal page runs cd.",
            "استخدم هنا: الأداة المفتوحة تعيد التشغيل داخل هذا المجلد، والصفحة العادية تنتقل إليه بـ cd."));
        hint.setTextSize(11.5f);
        hint.setTextColor(0xFF8A93A6);
        hint.setGravity(android.view.Gravity.CENTER);
        hint.setPadding(0, m7lDp(10), 0, 0);
        content.addView(hint);
        d.show();
    }

    private View m7lFolderRow(String text, Runnable onClick) {
        android.widget.TextView r = new android.widget.TextView(this);
        r.setText(text);
        r.setTextSize(15);
        r.setTextColor(0xFFF2F4F8);
        r.setSingleLine(true);
        r.setEllipsize(android.text.TextUtils.TruncateAt.MIDDLE);
        r.setPadding(m7lDp(12), m7lDp(12), m7lDp(12), m7lDp(12));
        r.setBackground(m7lRound(0xFF181D26, 0xFF232A36));
        android.widget.LinearLayout.LayoutParams lp = new android.widget.LinearLayout.LayoutParams(-1, -2);
        lp.bottomMargin = m7lDp(6);
        r.setLayoutParams(lp);
        r.setOnClickListener(v -> onClick.run());
        return r;
    }


    /** Apply the chosen folder to the page that is open now. */
    private void m7lUseFolderInCurrent(java.io.File dir) {
        TermuxService service = mTermuxService;
        TerminalSession cur = getCurrentSession();
        if (service == null || cur == null || mTermuxTerminalSessionActivityClient == null) { m7lOpenInFolder(dir); return; }
        String path = dir.getAbsolutePath();
        com.termux.shared.termux.shell.command.runner.terminal.TermuxSession tsx = service.getTermuxSessionForTerminalSession(cur);
        com.termux.shared.shell.command.ExecutionCommand ec = tsx != null ? tsx.getExecutionCommand() : null;
        boolean isTool = ec != null && ec.arguments != null && java.util.Arrays.toString(ec.arguments).contains("M7L_TOOL=1");

        if (m7lIsSuite(cur)) {
            // M7L tool menu: hand the folder to the running tool, it refreshes its file list in place
            try {
                java.io.File f = new java.io.File(com.termux.shared.termux.TermuxConstants.TERMUX_HOME_DIR_PATH + "/.m7l/picked_folder");
                f.getParentFile().mkdirs();
                try (java.io.FileOutputStream o = new java.io.FileOutputStream(f)) { o.write(path.getBytes("UTF-8")); }
            } catch (Exception ignored) {}
            cur.write("@@M7L_FOLDER\r");
            showToast("📁 " + path, false);
        } else if (isTool && cur.isRunning()) {
            m7lRestartTool(cur, ec, path);
            showToast("📁 " + path, false);
        } else if (cur.isRunning()) {
            // normal shell page: just cd into the folder
            cur.write("cd '" + path.replace("'", "'\\''") + "'\r");
            showToast("cd " + path, false);
        } else {
            m7lOpenInFolder(dir);
        }
        m7lRefreshTabs();
    }


    /** M7L tool menus set the terminal title to "M7L SUITE …" */
    private static boolean m7lIsSuite(TerminalSession s) {
        String t = s != null ? s.getTitle() : null;
        return s != null && s.isRunning() && t != null && t.startsWith("M7L SUITE");
    }

    /** ⬅ : inside an M7L tool -> back to the previous menu. */
    private void m7lBack() {
        TerminalSession cur = getCurrentSession();
        if (m7lIsSuite(cur)) cur.write("@@M7L_BACK\r");
        else showToast(m7lT("⬅ works inside M7L tools (back to the previous menu)", "⬅ يشتغل داخل أدوات M7L (رجوع للقائمة السابقة)"), false);
    }

    /** Restart a tool page in the same place: same command, given working directory. */
    private void m7lRestartTool(TerminalSession cur, com.termux.shared.shell.command.ExecutionCommand ec, String path) {
        TermuxService service = mTermuxService;
        if (service == null || mTermuxTerminalSessionActivityClient == null) return;
        String name = ec.shellName != null ? ec.shellName : cur.mSessionName;
        // Stored arguments are {processName, -c, command}; drop the process name before reusing them.
        String[] args = ec.arguments;
        int c = java.util.Arrays.asList(args).indexOf("-c");
        if (c > 0) args = java.util.Arrays.copyOfRange(args, c, args.length);
        com.termux.shared.termux.shell.command.runner.terminal.TermuxSession ns =
            service.createTermuxSession(TermuxConstants.TERMUX_BIN_PREFIX_DIR_PATH + "/bash", args, null, path, false, name);
        if (ns == null) return;
        mTermuxTerminalSessionActivityClient.setCurrentSession(ns.getTerminalSession());
        m7lClosing.add(cur);
        cur.finishIfRunning();
        // removing the old page may switch tabs; make sure we stay on the restarted tool
        final TerminalSession keep = ns.getTerminalSession();
        mTerminalView.postDelayed(() -> {
            if (mTermuxTerminalSessionActivityClient != null && keep.isRunning())
                mTermuxTerminalSessionActivityClient.setCurrentSession(keep);
            m7lRefreshTabs();
        }, 500);
    }

    /** ⟳ : tool page -> start the tool again from the beginning; normal page -> clear the screen. */
    private void m7lRestartCurrent() {
        TermuxService service = mTermuxService;
        TerminalSession cur = getCurrentSession();
        if (service == null || cur == null) return;
        com.termux.shared.termux.shell.command.runner.terminal.TermuxSession tsx = service.getTermuxSessionForTerminalSession(cur);
        com.termux.shared.shell.command.ExecutionCommand ec = tsx != null ? tsx.getExecutionCommand() : null;
        boolean isTool = ec != null && ec.arguments != null && java.util.Arrays.toString(ec.arguments).contains("M7L_TOOL=1");
        if (isTool) {
            String cwd = cur.getCwd();
            if (cwd == null) cwd = ec.workingDirectory;
            if (cwd == null) cwd = TermuxConstants.TERMUX_HOME_DIR_PATH;
            if (cur.isRunning()) {
                m7lRestartTool(cur, ec, cwd);
            } else {
                // tool already ended: open it again, drop the finished page
                String[] args = ec.arguments;
                int c = java.util.Arrays.asList(args).indexOf("-c");
                if (c > 0) args = java.util.Arrays.copyOfRange(args, c, args.length);
                com.termux.shared.termux.shell.command.runner.terminal.TermuxSession ns =
                    service.createTermuxSession(TermuxConstants.TERMUX_BIN_PREFIX_DIR_PATH + "/bash", args, null, cwd, false,
                        ec.shellName != null ? ec.shellName : cur.mSessionName);
                if (ns != null && mTermuxTerminalSessionActivityClient != null) {
                    mTermuxTerminalSessionActivityClient.removeFinishedSession(cur);
                    mTermuxTerminalSessionActivityClient.setCurrentSession(ns.getTerminalSession());
                }
            }
            showToast(m7lT("⟳ Restarted", "⟳ أعيد التشغيل"), false);
        } else if (cur.isRunning()) {
            cur.write("\u0015clear\r");   // Ctrl+U (wipe typed text) + clear
        }
        m7lRefreshTabs();
    }

    // ------------------------------------------------------------------ M7L root mode

    private boolean m7lRootMode() {
        return getSharedPreferences("m7l_prefs", MODE_PRIVATE).getBoolean("root_mode", false);
    }

    /** Path of the su binary, or null if the device is not rooted. */
    public static String m7lSuPath() {
        String[] paths = {"/system/bin/su", "/system/xbin/su", "/sbin/su", "/su/bin/su", "/debug_ramdisk/su",
            "/data/adb/ksu/bin/su", "/data/adb/ap/bin/su", "/system/sbin/su", "/vendor/bin/su"};
        for (String p : paths) if (new java.io.File(p).exists()) return p;
        return null;
    }

    private void m7lToggleRoot() {
        boolean on = !m7lRootMode();
        if (on && m7lSuPath() == null) {
            Object[] shell = m7lDialogShell("#", 0xFFE53945, m7lT("Device is not rooted", "الجهاز غير مروّت"));
            final android.app.Dialog d = (android.app.Dialog) shell[0];
            android.widget.LinearLayout content = (android.widget.LinearLayout) shell[1];
            android.widget.TextView msg = new android.widget.TextView(this);
            msg.setText(m7lT("Root mode needs a rooted phone (Magisk / KernelSU / APatch). Normal mode stays on.",
                "وضع الروت يحتاج جوال مروّت (Magisk أو KernelSU أو APatch). سيبقى الوضع العادي."));
            msg.setTextColor(0xFF8A93A6);
            msg.setGravity(android.view.Gravity.CENTER);
            msg.setPadding(0, 0, 0, m7lDp(16));
            content.addView(msg);
            android.widget.TextView okb = m7lButton(m7lT("OK", "حسناً"), 0xFFE53945, 0xFF8B5CF6, true);
            okb.setOnClickListener(v -> d.dismiss());
            content.addView(okb);
            d.show();
            return;
        }
        getSharedPreferences("m7l_prefs", MODE_PRIVATE).edit().putBoolean("root_mode", on).apply();
        m7lUpdateRootUi();
        showToast(on ? m7lT("# ROOT mode: new pages (+) open as root", "# وضع الروت: الصفحات الجديدة (+) تفتح كروت")
                     : m7lT("Normal mode", "الوضع العادي"), false);
        if (on) m7lNewRootSession();
    }

    private void m7lUpdateRootUi() {
        boolean on = m7lRootMode();
        if (m7lRootBtn != null) {
            m7lRootBtn.setTextColor(on ? 0xFFFFFFFF : 0xFF8A93A6);
            m7lRootBtn.setBackground(on ? m7lRound(0xFFE53945, 0xFFE53945) : m7lRound(0xFF1F2632, 0xFF2A3140));
        }
        android.widget.TextView b = findViewById(R.id.m7l_banner);
        if (b != null) b.setText(on ? "M7L TEAM TERMUX  #ROOT" : "M7L TEAM TERMUX");
    }

    /** New page running a root shell (falls back with a message if root is denied). */
    private void m7lNewRootSession() {
        TermuxService service = mTermuxService;
        String su = m7lSuPath();
        if (service == null || mTermuxTerminalSessionActivityClient == null) return;
        if (su == null) { m7lToggleRoot(); return; }
        String bash = TermuxConstants.TERMUX_BIN_PREFIX_DIR_PATH + "/bash";
        String script = "echo -e '\\e[1;31m[M7L] # ROOT MODE\\e[0m  requesting root...'; " +
            "'" + su + "' -p -c 'export PATH=\"$PATH:/system/bin:/system/xbin\"; exec " + bash + " -l' " +
            "|| { echo; echo -e '\\e[31m[M7L] Root access denied\\e[0m'; read -p 'Press Enter to close...' _; }";
        com.termux.shared.termux.shell.command.runner.terminal.TermuxSession ns =
            service.createTermuxSession(bash, new String[]{"-c", script}, null, TermuxConstants.TERMUX_HOME_DIR_PATH, false, "# root");
        if (ns == null) return;
        mTermuxTerminalSessionActivityClient.setCurrentSession(ns.getTerminalSession());
        m7lRefreshTabs();
    }

    /** New page (session) whose working directory is the chosen folder. */
    private void m7lOpenInFolder(java.io.File dir) {
        TermuxService service = mTermuxService;
        if (service == null || mTermuxTerminalSessionActivityClient == null) return;
        com.termux.shared.termux.shell.command.runner.terminal.TermuxSession s =
            service.createTermuxSession(null, null, null, dir.getAbsolutePath(), false, "📁 " + dir.getName());
        if (s == null) return;
        mTermuxTerminalSessionActivityClient.setCurrentSession(s.getTerminalSession());
        m7lRefreshTabs();
        showToast(dir.getAbsolutePath(), false);
    }

}
