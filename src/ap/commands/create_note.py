from .command import Command
import json
import html
import logging

class CreateNoteCommand(Command):
    def __init__(self, args, env):
        super().__init__(args, env)
        self.source = " ".join(args.source)
        self.public = args.public
        self.followers_only = args.followers_only
        self.private = args.private
        self.to = args.to
        self.cc = args.cc
        self.in_reply_to = args.in_reply_to
        self.attachment = getattr(args, "attachment", None)

    def run(self):
        html, tags = self.transform_microsyntax(self.source)
        obj = {
            "type": "Note",
            "source": {"mediaType": "text/plain", "content": self.source},
            "tag": tags,
            "content": html,
        }
        if self.in_reply_to:
            obj["inReplyTo"] = self.in_reply_to
        if self.attachment:
            attachments = []
            for att_id in self.attachment:
                try:
                    att_obj = self.get_object(att_id)
                    if isinstance(att_obj, dict):
                        attachments.append(
                            {k: v for k, v in att_obj.items() if k != "@context"}
                        )
                    else:
                        attachments.append(att_id)
                except Exception as e:
                    logging.warning("Could not reference attachment %s: %s", att_id, e)
                    attachments.append(att_id)
            obj["attachment"] = attachments

        act = {
            "to": [],
            "cc": [],
            "type": "Create",
             "object": obj
        }

        if self.public:
            act["to"].append("https://www.w3.org/ns/activitystreams#Public")
        elif self.followers_only:
            actor = self.logged_in_actor()
            if actor is None:
                raise Exception("Not logged in")
            followers = actor.get("followers", None)
            if followers is None:
                raise Exception("No followers collection found")
            followers_id = self.to_id(followers)
            act["to"].append(followers_id)
        elif self.private:
            pass

        if self.to:
            for to in self.to:
                act["to"].append(self.get_actor_id(to))
        if self.cc:
            for cc in self.cc:
                act["cc"].append(self.get_actor_id(cc))

        result = self.do_activity(act)

        print(json.dumps(result, indent=4))
