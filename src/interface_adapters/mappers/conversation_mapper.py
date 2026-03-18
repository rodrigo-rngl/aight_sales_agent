from src.infrastructure.db.models import Conversation as ConversationModel
from src.domain.entities.Conversation import Conversation as ConversationEntity


class ConversationMapper:
    def model_to_entity(self, model: ConversationModel) -> ConversationEntity:
        return ConversationEntity(
            id=model.id,
            status=model.status.value,
            created_at=model.created_at,
            updated_at=model.updated_at
        )
