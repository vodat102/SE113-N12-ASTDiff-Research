class Checkout {
    static int lateCheckoutRate(int hour, int minute) {
        int t = hour * 60 + minute;
        if (t <= 12 * 60) return 0;
        if (t <= 15 * 60) return 30;
        if (t <= 18 * 60) return 50;
        return 100;
    }
    static int lateCheckoutFee(int nightlyRate, int hour, int minute) {
        return nightlyRate * lateCheckoutRate(hour, minute) / 100;
    }
}
