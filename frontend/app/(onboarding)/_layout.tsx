import { Stack } from 'expo-router';

export default function OnboardingLayout() {
  return (
    <Stack screenOptions={{ headerShown: false }}>
      <Stack.Screen name="university-selection" options={{ headerShown: false }} />
    </Stack>
  );
}
