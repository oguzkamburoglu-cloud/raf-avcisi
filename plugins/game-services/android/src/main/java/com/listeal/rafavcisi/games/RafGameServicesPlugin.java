package com.listeal.rafavcisi.games;

import android.content.Intent;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import com.google.android.gms.games.GamesSignInClient;
import com.google.android.gms.games.PlayGames;
import com.google.android.gms.games.PlayGamesSdk;
import com.google.android.gms.games.SnapshotsClient;
import com.google.android.gms.games.playergameevent.PlayerGameEvent;
import java.util.Iterator;
import java.util.concurrent.Executor;
import java.util.concurrent.Executors;
import org.json.JSONObject;
import com.google.android.gms.games.snapshot.Snapshot;
import com.google.android.gms.games.snapshot.SnapshotMetadataChange;
import java.nio.charset.StandardCharsets;
import com.google.android.play.core.review.ReviewInfo;
import com.google.android.play.core.review.ReviewManager;
import com.google.android.play.core.review.ReviewManagerFactory;

/**
 * Google Play Games leaderboards and achievements for Raf Avcısı. Stays switched off (available = false)
 * until res/values/games-ids.xml holds the Play Games project id and leaderboard ids,
 * so the app never crashes before Play Console setup is done.
 * cloudLoad / cloudSave keep the player's progress in Play Games Saved Games (one snapshot,
 * "raf_avcisi_save"), so it follows the player to a new phone (Play Games Level Up: cloud save).
 * Saved Games must be switched on in Play Console (Play Games services > Configuration).
 * gameEvent sends one Game Stats event (Play Games Level Up: Game Stats); the event names and
 * properties must match the schema in Play Console (store/play-games/game-stats/).
 * requestReview opens the Google Play in-app review sheet (Play decides if it shows; it works
 * without Play Games, so it does not depend on "ready").
 */
@CapacitorPlugin(name = "RafGameServices")
public class RafGameServicesPlugin extends Plugin {

    private boolean ready = false;

    /** Saved Games results are read and written here, not on the main thread (snapshot file I/O caused ANRs). */
    private final Executor io = Executors.newSingleThreadExecutor(r -> {
        Thread t = new Thread(r, "RafGameServices-io");
        t.setDaemon(true);
        return t;
    });

    private String res(String name) {
        int id = getContext().getResources().getIdentifier(name, "string", getContext().getPackageName());
        if (id == 0) return "";
        String v = getContext().getString(id);
        return v == null ? "" : v.trim();
    }

    @Override
    public void load() {
        if (!res("game_services_project_id").matches("\\d+")) return;
        try {
            PlayGamesSdk.initialize(getContext());
            ready = true;
        } catch (Exception e) {
            ready = false;
        }
    }

    private void done(PluginCall call, String key, boolean value) {
        JSObject r = new JSObject();
        r.put(key, value);
        call.resolve(r);
    }

    @PluginMethod
    public void available(PluginCall call) {
        done(call, "available", ready);
    }

    @PluginMethod
    public void signIn(PluginCall call) {
        if (!ready || getActivity() == null) { done(call, "authenticated", false); return; }
        GamesSignInClient client = PlayGames.getGamesSignInClient(getActivity());
        client.isAuthenticated().addOnCompleteListener(t -> {
            boolean ok = t.isSuccessful() && t.getResult() != null && t.getResult().isAuthenticated();
            if (ok || !Boolean.TRUE.equals(call.getBoolean("interactive", false))) { done(call, "authenticated", ok); return; }
            client.signIn().addOnCompleteListener(t2 ->
                done(call, "authenticated", t2.isSuccessful() && t2.getResult() != null && t2.getResult().isAuthenticated()));
        });
    }

    @PluginMethod
    public void submitScore(PluginCall call) {
        String board = res("leaderboard_" + call.getString("leaderboard", ""));
        Integer score = call.getInt("score");
        if (!ready || board.isEmpty() || score == null || getActivity() == null) { done(call, "sent", false); return; }
        PlayGames.getLeaderboardsClient(getActivity()).submitScore(board, score);
        done(call, "sent", true);
    }

    @PluginMethod
    public void unlock(PluginCall call) {
        String achievement = res("achievement_" + call.getString("achievement", ""));
        if (!ready || achievement.isEmpty() || getActivity() == null) { done(call, "sent", false); return; }
        PlayGames.getAchievementsClient(getActivity()).unlock(achievement);
        done(call, "sent", true);
    }

    @PluginMethod
    public void showAchievements(PluginCall call) {
        if (!ready || getActivity() == null) { done(call, "shown", false); return; }
        PlayGames.getAchievementsClient(getActivity()).getAchievementsIntent()
            .addOnSuccessListener(intent -> { getActivity().startActivityForResult(intent, 9003); done(call, "shown", true); })
            .addOnFailureListener(e -> done(call, "shown", false));
    }

    @PluginMethod
    public void showLeaderboard(PluginCall call) {
        String board = res("leaderboard_" + call.getString("leaderboard", ""));
        if (!ready || board.isEmpty() || getActivity() == null) { done(call, "shown", false); return; }
        PlayGames.getLeaderboardsClient(getActivity()).getLeaderboardIntent(board)
            .addOnSuccessListener(intent -> { getActivity().startActivityForResult(intent, 9004); done(call, "shown", true); })
            .addOnFailureListener(e -> done(call, "shown", false));
    }

    @PluginMethod
    public void requestReview(PluginCall call) {
        if (getActivity() == null) { done(call, "requested", false); return; }
        try {
            ReviewManager manager = ReviewManagerFactory.create(getContext());
            manager.requestReviewFlow().addOnCompleteListener(t -> {
                if (!t.isSuccessful() || getActivity() == null) { done(call, "requested", false); return; }
                ReviewInfo info = t.getResult();
                manager.launchReviewFlow(getActivity(), info).addOnCompleteListener(t2 -> done(call, "requested", true));
            });
        } catch (Exception e) {
            done(call, "requested", false);
        }
    }

    private static final String SAVE_NAME = "raf_avcisi_save";

    /** Reads the cloud save. Resolves {ok, found, data}; ok = false when Saved Games cannot be used. */
    @PluginMethod
    public void cloudLoad(PluginCall call) {
        if (!ready || getActivity() == null) { JSObject r = new JSObject(); r.put("ok", false); call.resolve(r); return; }
        SnapshotsClient sc = PlayGames.getSnapshotsClient(getActivity());
        sc.open(SAVE_NAME, true, SnapshotsClient.RESOLUTION_POLICY_MOST_RECENTLY_MODIFIED)
            .addOnCompleteListener(io, t -> {
                JSObject r = new JSObject();
                if (!t.isSuccessful() || t.getResult() == null || t.getResult().isConflict() || t.getResult().getData() == null) {
                    r.put("ok", false); call.resolve(r); return;
                }
                Snapshot s = t.getResult().getData();
                try {
                    byte[] b = s.getSnapshotContents().readFully();
                    r.put("ok", true);
                    r.put("found", b != null && b.length > 0);
                    r.put("data", b == null ? "" : new String(b, StandardCharsets.UTF_8));
                } catch (Exception e) {
                    r.put("ok", false);
                }
                sc.discardAndClose(s);
                call.resolve(r);
            });
    }

    /** Writes the cloud save: data (text, at most 3 MB) and desc (shown in Play Games). Resolves {saved}. */
    @PluginMethod
    public void cloudSave(PluginCall call) {
        String data = call.getString("data", "");
        if (!ready || getActivity() == null || data == null || data.isEmpty()) { done(call, "saved", false); return; }
        String desc = call.getString("desc", "");
        SnapshotsClient sc = PlayGames.getSnapshotsClient(getActivity());
        sc.open(SAVE_NAME, true, SnapshotsClient.RESOLUTION_POLICY_MOST_RECENTLY_MODIFIED)
            .addOnCompleteListener(io, t -> {
                if (!t.isSuccessful() || t.getResult() == null || t.getResult().isConflict() || t.getResult().getData() == null) {
                    done(call, "saved", false); return;
                }
                Snapshot s = t.getResult().getData();
                s.getSnapshotContents().writeBytes(data.getBytes(StandardCharsets.UTF_8));
                SnapshotMetadataChange change = new SnapshotMetadataChange.Builder()
                    .setDescription(desc == null ? "" : desc)
                    .build();
                sc.commitAndClose(s, change).addOnCompleteListener(io, t2 -> done(call, "saved", t2.isSuccessful()));
            });
    }

    /** Game Stats: {name, props: {key: number | boolean | string}, upload}. Whole numbers go as INT64. */
    @PluginMethod
    public void gameEvent(PluginCall call) {
        String name = call.getString("name", "");
        if (!ready || getActivity() == null || name == null || name.isEmpty()) { done(call, "sent", false); return; }
        try {
            PlayerGameEvent.Builder b = new PlayerGameEvent.Builder(name);
            JSONObject props = call.getObject("props", new JSObject());
            Iterator<String> it = props.keys();
            while (it.hasNext()) {
                String k = it.next();
                Object v = props.get(k);
                if (v instanceof Boolean) b.addProperty(k, (Boolean) v);
                else if (v instanceof Integer || v instanceof Long) b.addProperty(k, ((Number) v).longValue());
                else if (v instanceof Number) b.addProperty(k, ((Number) v).doubleValue());
                else if (v != null) b.addProperty(k, String.valueOf(v));
            }
            com.google.android.gms.games.GameStatsClient gs = PlayGames.getGameStatsClient(getActivity());
            gs.recordEvent(b.build());
            if (Boolean.TRUE.equals(call.getBoolean("upload", false))) gs.requestEventsUpload();
            done(call, "sent", true);
        } catch (Exception e) {
            done(call, "sent", false);
        }
    }
}
