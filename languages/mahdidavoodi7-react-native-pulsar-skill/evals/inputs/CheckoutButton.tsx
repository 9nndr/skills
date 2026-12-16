import { useState } from 'react';
import { ActivityIndicator, Pressable, StyleSheet, Text } from 'react-native';
import { submitOrder } from '../api/orders';

type Props = {
  cartId: string;
  onSuccess: (orderId: string) => void;
  onError: (message: string) => void;
};

export function CheckoutButton({ cartId, onSuccess, onError }: Props) {
  const [busy, setBusy] = useState(false);

  const handlePress = async () => {
    if (busy) return;
    setBusy(true);
    try {
      const { orderId } = await submitOrder(cartId);
      onSuccess(orderId);
    } catch (e) {
      onError(e instanceof Error ? e.message : 'Payment failed');
    } finally {
      setBusy(false);
    }
  };

  return (
    <Pressable
      accessibilityRole="button"
      disabled={busy}
      onPress={handlePress}
      style={({ pressed }) => [styles.button, pressed && styles.pressed, busy && styles.busy]}
    >
      {busy ? <ActivityIndicator color="#fff" /> : <Text style={styles.label}>Pay now</Text>}
    </Pressable>
  );
}

const styles = StyleSheet.create({
  button: { backgroundColor: '#111', borderRadius: 12, paddingVertical: 16, alignItems: 'center' },
  pressed: { opacity: 0.85 },
  busy: { opacity: 0.6 },
  label: { color: '#fff', fontSize: 17, fontWeight: '600' },
});
