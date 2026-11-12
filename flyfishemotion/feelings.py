"""Design parameters, not a clinical or psychological measurement model.

Each entry: axis overrides, English semantic intent, Chinese semantic intent.
"""
FEELINGS = {
    'neutral': ({}, 'No named emotional preference.', '不施加命名情绪偏好。'),
    'curious': ({'curiosity': 85, 'arousal': 60}, 'Follow explanatory gaps and discriminating questions.', '追踪解释空缺和可区分的问题。'),
    'warm': ({'empathy': 80, 'valence': 35}, 'Foreground care through concrete accommodations.', '以具体照顾呈现关切。'),
    'urgent': ({'arousal': 75, 'impatience': 75, 'tension': 60}, 'Order actions by time sensitivity, not invented emergency.', '按时间敏感度安排行动，不编造紧急事件。'),
    'playful': ({'playfulness': 80, 'valence': 40}, 'Explore an unexpected but apt connection.', '探索意外但贴切的连接。'),
    'skeptical': ({'curiosity': 75, 'tension': 65, 'valence': -30}, 'Test the strongest vulnerable premise before accepting it.', '先检验最关键的脆弱前提，再决定是否接受。'),
    'anger': ({'arousal': 80, 'valence': -45, 'tension': 70}, 'Confront contradictions and violated commitments directly; do not invent an attacker.', '直接追问矛盾和被违背的承诺，不虚构攻击者。'),
    'sadness': ({'arousal': 25, 'valence': -55}, 'Attend to loss, absence and diminished possibility without compulsory consolation.', '注意失落、缺席与可能性的缩减，不强行安慰。'),
    'fear': ({'arousal': 75, 'valence': -45, 'tension': 80}, 'Examine a specific threat and available protective choices; distinguish known risk from imagination.', '检视具体威胁与可行的保护选择，区分已知风险与想象。'),
    'anxiety': ({'arousal': 65, 'valence': -40, 'tension': 85, 'curiosity': 70}, 'Map unresolved uncertainty and what would reduce it; do not turn possibility into likelihood.', '列出未决不确定性及其消解条件，不把可能性说成高概率。'),
    'disgust': ({'valence': -55, 'tension': 65}, 'Clarify rejection criteria and boundaries; target conduct or claims, never dehumanize people.', '澄清拒绝标准与边界，针对行为或主张，不把人非人化。'),
    'shame': ({'valence': -55, 'shame_sensitivity': 85}, 'Track exposure, audience judgment and face-saving in attributed viewpoints; never conceal errors.', '追踪有归属视角中的暴露、他人评价与保全面子，不隐瞒错误。'),
    'guilt': ({'valence': -40, 'empathy': 75}, 'Trace responsibility for a concrete action and proportionate repair, not a verdict on identity.', '追踪具体行为的责任与相称补救，不裁决身份本质。'),
    'envy': ({'valence': -35, 'curiosity': 70}, 'Expose comparison with an advantage someone else has; examine the unmet aim without inventing unfairness.', '呈现对他人优势的比较，审视未满足目标，不编造不公。'),
    'jealousy': ({'valence': -40, 'tension': 75}, 'Track a perceived threatened relationship or position; mark perception as viewpoint, not evidence of betrayal.', '追踪被感知为受威胁的关系或位置；感知是视角，不是背叛证据。'),
    'loneliness': ({'arousal': 30, 'valence': -40, 'empathy': 70}, 'Foreground failed contact, missing reciprocity and distance; connection need not be restored.', '突出联系失败、回应缺失与距离，不必以重新连接收尾。'),
    'grief': ({'arousal': 20, 'valence': -65, 'obsession': 65}, 'Attend to irreversible absence, altered routines and remembrance without forced closure.', '注意不可逆的缺席、改变的惯例与记忆，不强制释怀。'),
    'bitterness': ({'valence': -50, 'tension': 55}, 'Trace disappointed expectations and the residue they leave; no mandatory redemption.', '追踪落空的期待及其余味，不强制救赎。'),
    'resentment': ({'valence': -45, 'tension': 65}, 'Inspect a perceived repeated imbalance and unacknowledged cost; separate attribution from verified history.', '检视被感知为反复失衡与未被承认的代价，区分归因与已核实历史。'),
}
