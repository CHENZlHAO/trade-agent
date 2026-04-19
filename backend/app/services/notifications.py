import apprise
from typing import Optional
from loguru import logger
from ..core.config import settings


class NotificationService:
    """
    Notification service using Apprise
    Supports Telegram, Discord, Email, etc.
    """

    def __init__(self):
        self.apobj = apprise.Apprise()
        self._setup_notifications()

    def _setup_notifications(self) -> None:
        """Setup notification URLs"""
        # Telegram
        if settings.telegram_bot_token and settings.telegram_chat_id:
            telegram_url = f"tgram://{settings.telegram_bot_token}/{settings.telegram_chat_id}/"
            self.apobj.add(telegram_url)
            logger.info("Telegram notification configured")
        elif settings.mock_mode:
            logger.info("Mock mode: no notification configured")

    def send_notification(self, title: str, body: str) -> bool:
        """Send a notification"""
        if settings.mock_mode and not (settings.telegram_bot_token and settings.telegram_chat_id):
            logger.info(f"[MOCK Notification] {title}:\n{body}")
            return True

        success = self.apobj.notify(
            body=body,
            title=title,
        )
        if success:
            logger.debug(f"Notification sent: {title}")
        else:
            logger.warning(f"Failed to send notification: {title}")
        return success

    def send_trade_execution(self, side: str, symbol: str, amount: float, price: float, regime: str) -> bool:
        """Send notification when trade is executed"""
        title = f"🤖 Binance Hermes Agent: {side.upper()} Executed"
        body = (
            f"**Trade Details:**\n\n"
            f"• **Side:** {side.upper()}\n"
            f"• **Symbol:** {symbol}\n"
            f"• **Amount:** {amount:.4f}\n"
            f"• **Price:** ${price:.2f}\n"
            f"• **Market Regime:** {regime.title()}\n"
        )
        return self.send_notification(title, body)

    def send_strategy_adjustment(self, parameter: str, old_value: float, new_value: float, reason: str) -> bool:
        """Send notification when strategy parameters are adjusted"""
        title = "📊 Strategy Parameters Updated"
        body = (
            f"**Parameter Adjustment:**\n\n"
            f"• **Parameter:** {parameter}\n"
            f"• **Old Value:** {old_value}\n"
            f"• **New Value:** {new_value}\n"
            f"• **Reason:** {reason}\n"
        )
        return self.send_notification(title, body)

    def send_daily_summary(self, total_trades: int, pnl: float, win_rate: float) -> bool:
        """Send daily performance summary"""
        emoji = "📈" if pnl >= 0 else "📉"
        title = f"{emoji} Daily Performance Summary"
        body = (
            f"**Daily Summary:**\n\n"
            f"• **Total Trades:** {total_trades}\n"
            f"• **Total PnL:** ${pnl:.2f}\n"
            f"• **Win Rate:** {win_rate:.1f}%\n"
        )
        return self.send_notification(title, body)


def get_notification_service() -> NotificationService:
    """Get notification service instance"""
    return NotificationService()
