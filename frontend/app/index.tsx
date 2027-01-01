import { useCallback, useEffect, useMemo, useState } from "react";
import {
  ActivityIndicator,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  View,
  useWindowDimensions,
} from "react-native";

import {
  createStatusCheck,
  fetchHealth,
  fetchStatusChecks,
  getBackendUrl,
  type StatusCheck,
} from "../lib/api";
import { formatTimestamp } from "../lib/format";
import { colors, radii, spacing } from "../lib/theme";

type HealthState = "checking" | "ok" | "error";

export default function Index() {
  const { width } = useWindowDimensions();
  const isWide = width >= 800;
  const [clientName, setClientName] = useState("");
  const [checks, setChecks] = useState<StatusCheck[]>([]);
  const [healthState, setHealthState] = useState<HealthState>("checking");
  const [healthLabel, setHealthLabel] = useState("Checking API");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  const backendUrl = useMemo(() => getBackendUrl(), []);

  const refresh = useCallback(async () => {
    setLoading(true);
    setError(null);
    setHealthState("checking");
    try {
      const [health, statusChecks] = await Promise.all([
        fetchHealth(),
        fetchStatusChecks(),
      ]);
      const healthy = health.status === "ok";
      setHealthState(healthy ? "ok" : "error");
      setHealthLabel(
        healthy ? `${health.app} API is reachable` : "API returned an unexpected health status",
      );
      setChecks(statusChecks);
    } catch (err) {
      const message = err instanceof Error ? err.message : "Unknown error";
      setHealthState("error");
      setHealthLabel("API is unreachable");
      setError(message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  const onSubmit = async () => {
    const trimmed = clientName.trim();
    if (!trimmed) {
      setError("Enter a client name before saving a status check.");
      return;
    }

    setSaving(true);
    setError(null);
    try {
      await createStatusCheck(trimmed);
      setClientName("");
      await refresh();
    } catch (err) {
      const message = err instanceof Error ? err.message : "Unknown error";
      setError(message);
    } finally {
      setSaving(false);
    }
  };

  return (
    <ScrollView contentContainerStyle={styles.page}>
      <View style={[styles.shell, isWide && styles.shellWide]}>
        <View style={styles.hero}>
          <Text style={styles.kicker}>NZ Bot</Text>
          <Text style={styles.title}>EnzyBot</Text>
          <Text style={styles.subtitle}>
            Record a client status check and review recent entries from the API.
          </Text>
        </View>

        <View style={[styles.grid, isWide && styles.gridWide]}>
          <View style={[styles.card, isWide && styles.cardHalf]}>
            <Text style={styles.cardLabel}>Backend</Text>
            <Text style={styles.cardValue}>{backendUrl || "Not configured"}</Text>
            <View style={styles.healthRow}>
              <View
                style={[
                  styles.dot,
                  healthState === "ok" && styles.dotOk,
                  healthState === "error" && styles.dotError,
                ]}
              />
              <Text
                style={[
                  styles.health,
                  healthState === "error" && styles.healthError,
                  healthState === "checking" && styles.healthChecking,
                ]}
              >
                {healthLabel}
              </Text>
            </View>
          </View>

          <View style={[styles.card, isWide && styles.cardHalf]}>
            <Text style={styles.cardLabel}>New status check</Text>
            <TextInput
              value={clientName}
              onChangeText={setClientName}
              placeholder="Client name"
              placeholderTextColor={colors.textMuted}
              style={styles.input}
              autoCapitalize="none"
              editable={!saving}
              onSubmitEditing={() => void onSubmit()}
            />
            <Pressable
              onPress={() => void onSubmit()}
              style={[styles.button, saving && styles.buttonDisabled]}
              disabled={saving}
            >
              <Text style={styles.buttonText}>{saving ? "Saving…" : "Save check"}</Text>
            </Pressable>
          </View>
        </View>

        {error ? <Text style={styles.error}>{error}</Text> : null}

        <View style={styles.listHeader}>
          <Text style={styles.cardLabel}>Recent checks</Text>
          <Pressable onPress={() => void refresh()} style={styles.refreshButton}>
            <Text style={styles.refresh}>Refresh</Text>
          </Pressable>
        </View>

        {loading ? (
          <ActivityIndicator color={colors.accent} />
        ) : checks.length === 0 ? (
          <View style={styles.emptyCard}>
            <Text style={styles.emptyTitle}>No status checks yet</Text>
            <Text style={styles.empty}>Save a client name to create the first entry.</Text>
          </View>
        ) : (
          checks.map((check) => (
            <View key={check.id} style={styles.row}>
              <Text style={styles.rowTitle}>{check.client_name}</Text>
              <Text style={styles.rowMeta}>{formatTimestamp(check.timestamp)}</Text>
            </View>
          ))
        )}
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  page: {
    backgroundColor: colors.background,
    minHeight: "100%",
    paddingHorizontal: spacing.lg,
    paddingVertical: spacing.xl,
  },
  shell: {
    width: "100%",
    maxWidth: 920,
    alignSelf: "center",
    gap: spacing.md,
  },
  shellWide: {
    paddingHorizontal: spacing.sm,
  },
  hero: {
    gap: spacing.xs,
    marginBottom: spacing.sm,
  },
  kicker: {
    color: colors.accent,
    fontSize: 13,
    letterSpacing: 1.4,
    textTransform: "uppercase",
    fontWeight: "700",
  },
  title: {
    color: colors.text,
    fontSize: 36,
    fontWeight: "700",
  },
  subtitle: {
    color: colors.textMuted,
    fontSize: 16,
    lineHeight: 24,
    maxWidth: 560,
  },
  grid: {
    gap: spacing.md,
  },
  gridWide: {
    flexDirection: "row",
  },
  card: {
    backgroundColor: colors.surface,
    borderRadius: radii.lg,
    borderWidth: 1,
    borderColor: colors.border,
    padding: spacing.md,
    gap: spacing.sm,
  },
  cardHalf: {
    flex: 1,
  },
  cardLabel: {
    color: colors.textMuted,
    fontSize: 12,
    fontWeight: "700",
    letterSpacing: 0.8,
    textTransform: "uppercase",
  },
  cardValue: {
    color: colors.text,
    fontSize: 14,
  },
  healthRow: {
    flexDirection: "row",
    alignItems: "center",
    gap: spacing.sm,
  },
  dot: {
    width: 8,
    height: 8,
    borderRadius: 4,
    backgroundColor: colors.warning,
  },
  dotOk: {
    backgroundColor: colors.success,
  },
  dotError: {
    backgroundColor: colors.danger,
  },
  health: {
    color: colors.success,
    fontSize: 14,
  },
  healthError: {
    color: colors.danger,
  },
  healthChecking: {
    color: colors.warning,
  },
  input: {
    borderWidth: 1,
    borderColor: colors.border,
    borderRadius: radii.sm,
    color: colors.text,
    paddingHorizontal: 12,
    paddingVertical: 10,
    backgroundColor: colors.surfaceMuted,
  },
  button: {
    backgroundColor: colors.accentStrong,
    borderRadius: radii.sm,
    paddingVertical: 12,
    alignItems: "center",
  },
  buttonDisabled: {
    opacity: 0.6,
  },
  buttonText: {
    color: colors.text,
    fontWeight: "700",
  },
  error: {
    color: colors.danger,
  },
  listHeader: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    marginTop: spacing.sm,
  },
  refreshButton: {
    paddingVertical: 4,
    paddingHorizontal: 2,
  },
  refresh: {
    color: colors.accent,
    fontWeight: "600",
  },
  emptyCard: {
    backgroundColor: colors.surface,
    borderRadius: radii.md,
    borderWidth: 1,
    borderColor: colors.border,
    padding: spacing.lg,
    gap: spacing.xs,
  },
  emptyTitle: {
    color: colors.text,
    fontSize: 16,
    fontWeight: "600",
  },
  empty: {
    color: colors.textMuted,
  },
  row: {
    backgroundColor: colors.surface,
    borderRadius: radii.md,
    borderWidth: 1,
    borderColor: colors.border,
    padding: spacing.md,
    gap: 4,
  },
  rowTitle: {
    color: colors.text,
    fontSize: 16,
    fontWeight: "600",
  },
  rowMeta: {
    color: colors.textMuted,
    fontSize: 13,
  },
});
